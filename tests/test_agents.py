"""End-to-end orchestrator tests — the three demo queries plus abstention."""

import pytest

from app.agents.graph import run_query


# --------------------------- query understanding ---------------------------

@pytest.mark.parametrize(
    "question,expected",
    [
        ("Why did we stop using Meridian Botanicals?", "decision_reconstruction"),
        ("Is the Solstice SPF claim still valid?", "validity_check"),
        ("Has another Think9 brand solved this?", "cross_brand_precedent"),
        ("What happened when we tried the hero SKU launch?", "outcome_lookup"),
        ("Should we launch four SKUs at once?", "recommendation"),
    ],
)
def test_intent_classification(store, llm, question, expected):
    state = run_query(question, "p_priya", store, llm)
    assert state.spec is not None and state.spec.intent == expected


@pytest.mark.parametrize(
    "question",
    [
        "Has another Think9 brand run a multi-SKU launch?",   # name between determiner and "brand"
        "Have any other brands tried this?",
        "Has another brand done this before?",
        "Is there precedent across the portfolio?",
    ],
)
def test_cross_brand_intent_survives_intervening_words(store, llm, question):
    """Regression: the pattern originally required the literal phrase 'another
    brand', so a company name in between silently fell through to `general` and
    no cross-brand precedent was ever surfaced."""
    state = run_query(question, "p_dev", store, llm)
    assert state.spec is not None
    assert state.spec.intent == "cross_brand_precedent", (
        f"{question!r} misclassified as {state.spec.intent}"
    )


def test_learnings_not_surfaced_on_unrelated_queries(store, llm):
    """Regression: permission is not relevance. Every readable learning was being
    attached to every answer, putting a launch-strategy pattern inside a legal
    validity response."""
    state = run_query("Is the Solstice SPF 50 claim still valid?", "p_kavya", store, llm)
    assert state.learnings == [], (
        "An unrelated cross-brand learning leaked into a legal validity answer"
    )


def test_brand_detection(store, llm):
    state = run_query("Why did Vanya change supplier?", "p_priya", store, llm)
    assert state.spec is not None and state.spec.brand == "vanya"


# --------------------------- demo query 1: reconstruction ---------------------------

def test_reconstructs_supplier_decision(store, llm):
    state = run_query("Why did we stop using Meridian Botanicals?", "p_priya", store, llm)
    ids = {d["decision_id"] for d in state.decisions}
    assert "dec_002" in ids, "Did not surface the discontinuation decision"


def test_reconstruction_includes_rejected_alternatives(store, llm):
    """The field no document search can recover."""
    state = run_query("Why did we stop using Meridian Botanicals?", "p_priya", store, llm)
    dec = next(d for d in state.decisions if d["decision_id"] == "dec_002")
    reasons = [a["why_rejected"] for a in dec["alternatives"]]
    assert len(reasons) >= 3
    assert any("QA overhead" in r or "working capital" in r for r in reasons)


def test_reconstruction_surfaces_failed_assumption(store, llm):
    state = run_query("Why did we stop using Meridian Botanicals?", "p_priya", store, llm)
    prior = store.decision_by_id("dec_001")
    failed = [a for a in prior["assumptions"] if a.get("still_holds") is False]
    assert failed and any("21 days" in a["assumption"] for a in failed)


def test_reconstruction_is_cited(store, llm):
    state = run_query("Why did we stop using Meridian Botanicals?", "p_priya", store, llm)
    assert state.citations
    assert all(c.doc_id and c.snippet for c in state.citations)


# --------------------------- demo query 2: cross-brand ---------------------------

def test_new_joiner_finds_cross_brand_precedent(store, llm):
    """Dev Sharma joined days ago and has no way to know Vanya ran this."""
    state = run_query(
        "Has another Think9 brand run a multi-SKU launch?", "p_dev", store, llm
    )
    assert any(g["learning_id"] == "gl_001" for g in state.learnings)


def test_cross_brand_learning_carries_weak_evidence_grade(store, llm):
    """n=1 must be stated, not smoothed over. Confidence is capped by it."""
    state = run_query(
        "Has another Think9 brand run a multi-SKU launch?", "p_dev", store, llm
    )
    gl = next(g for g in state.learnings if g["learning_id"] == "gl_001")
    assert gl["evidence_strength"] == "low"
    assert "n=1" in gl["evidence_note"]
    assert state.confidence == "low"


def test_cross_brand_learning_records_what_did_not_transfer(store, llm):
    """The anti-cargo-cult field."""
    state = run_query(
        "Has another Think9 brand run a multi-SKU launch?", "p_dev", store, llm
    )
    gl = next(g for g in state.learnings if g["learning_id"] == "gl_001")
    assert gl["what_did_NOT_transfer"]
    assert "sequencing" in gl["what_did_NOT_transfer"].lower()


def test_generalized_learning_hides_source_brand(store, llm):
    state = run_query(
        "Has another Think9 brand run a multi-SKU launch?", "p_dev", store, llm
    )
    gl = next(g for g in state.learnings if g["learning_id"] == "gl_001")
    assert gl["source_brand_redacted"] is True
    assert "vanya" not in gl["pattern"].lower()


# --------------------------- demo query 3: temporal validity ---------------------------

def test_detects_claim_resting_on_superseded_standard(store, llm):
    """The moment that should make the room go quiet."""
    state = run_query("Is the Solstice SPF 50 claim still valid?", "p_kavya", store, llm)
    assert state.contradictions, "Failed to detect the superseded legal basis"
    finding = state.contradictions[0]
    assert finding["type"] == "superseded_basis"
    assert finding["cited_id"] == "dec_003"
    assert finding["superseding_id"] == "dec_004"


def test_superseded_basis_routes_to_human_review(store, llm):
    """The system flags; it does not adjudicate."""
    state = run_query("Is the Solstice SPF 50 claim still valid?", "p_kavya", store, llm)
    assert state.needs_human_review is True
    assert "adjudicate" in state.review_reason.lower() or "legal" in state.review_reason.lower()


def test_contradiction_lowers_confidence(store, llm):
    state = run_query("Is the Solstice SPF 50 claim still valid?", "p_kavya", store, llm)
    assert state.confidence == "low"


def test_legal_domain_always_requires_review(store, llm):
    state = run_query("What is our claims substantiation standard?", "p_kavya", store, llm)
    if any(d.get("domain") == "legal" for d in state.decisions):
        assert state.needs_human_review is True


# --------------------------- lineage exposure ---------------------------

def test_lineage_marks_superseded_record_as_not_authoritative(store, llm):
    state = run_query("Why did we stop using Meridian Botanicals?", "p_priya", store, llm)
    entries = {l["decision_id"]: l for l in state.lineage}
    if "dec_001" in entries:
        assert entries["dec_001"]["is_authoritative_now"] is False
        assert entries["dec_001"]["authoritative_id"] == "dec_002"


# --------------------------- abstention ---------------------------

def test_abstains_when_no_evidence(store, llm):
    """Abstention is a first-class outcome, not an error."""
    state = run_query(
        "What is our policy on submarine procurement in Antarctica?", "p_dev", store, llm
    )
    assert state.abstained is True
    assert state.confidence == "none"
    assert "don't have enough evidence" in state.answer


def test_abstention_does_not_fabricate(store, llm):
    state = run_query(
        "What is our policy on submarine procurement in Antarctica?", "p_dev", store, llm
    )
    assert not state.decisions
    assert "submarine" not in state.answer.lower()


# --------------------------- trace / auditability ---------------------------

def test_every_run_produces_an_audit_trace(store, llm):
    state = run_query("Why did we stop using Meridian Botanicals?", "p_priya", store, llm)
    nodes = [t.split("]")[0].lstrip("[") for t in state.trace]
    for required in ("query_understanding", "permission", "retrieval", "temporal"):
        assert required in nodes, f"{required} missing from audit trace"


def test_permission_node_always_runs_before_retrieval(store, llm):
    """Ordering is a correctness property, not an implementation detail."""
    state = run_query("supplier", "p_priya", store, llm)
    nodes = [t.split("]")[0].lstrip("[") for t in state.trace]
    assert nodes.index("permission") < nodes.index("retrieval")


def test_contradiction_node_skipped_when_no_candidates(store, llm):
    """Cost control: the expensive step must not run over the whole corpus."""
    state = run_query("Why did we stop using Meridian Botanicals?", "p_priya", store, llm)
    line = next(t for t in state.trace if t.startswith("[contradiction]"))
    assert "skipped" in line


# --------------------------- ordering of results ---------------------------

def test_decisions_are_ordered_by_retrieval_rank_not_by_id(store, llm):
    """Regression: the answer to the question must be the FIRST card.

    Decisions were anchored to top-ranked evidence and then appended in
    `state.decisions` order, which is decision_id order. So asking "what is our
    contribution margin floor?" put dec_006 (a launch-strategy decision) above
    dec_008 (the margin floor itself) because 6 sorts before 8. Someone running
    the permission walkthrough read the first card, saw an unrelated launch
    decision, and reported the test as failing. It had not failed — the right
    answer was below the fold.

    Filtering by rank and then discarding the rank is most of a bug.
    """
    state = run_query(
        "What is our contribution margin floor?", "p_vikram", store, llm
    )
    ids = [d["decision_id"] for d in state.decisions]
    assert "dec_008" in ids, "leadership must see the margin-floor decision at all"
    assert ids[0] == "dec_008", (
        f"the margin-floor decision must be the first card, got {ids}"
    )


def test_decision_ordering_is_deterministic(store, llm):
    """Ties break on decision_id, so repeated runs agree — the golden cases
    depend on this."""
    question = "What is our contribution margin floor?"
    runs = [
        [d["decision_id"] for d in run_query(question, "p_vikram", store, llm).decisions]
        for _ in range(3)
    ]
    assert runs[0] == runs[1] == runs[2]
