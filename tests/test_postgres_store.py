"""PostgresStore — the production storage path, tested against a real database.

These tests skip cleanly when PostgreSQL is unavailable, so the suite still runs
offline with no infrastructure. When it IS available they assert the property the
architecture depends on: the two backends are interchangeable.

What is asserted as *identical*: reference data, temporal records, lineage, and
above all the permission boundary. What is asserted as *not regressing*: Postgres
must never lose a document or decision the in-memory store finds. Ranking may
differ — the in-memory store implements BM25 while Postgres uses ts_rank_cd
(cover-density, no IDF), which is documented in 06-tech-stack.md §3. Asserting
byte-identical ranking from two different ranking algorithms would be asserting
something false.
"""

from __future__ import annotations

import pytest

from conftest import requires_postgres  # noqa: F401  (registers the marker)

pytestmark = requires_postgres

SCOPE_SOURCING = frozenset(["g_all", "g_sourcing", "g_vanya"])
SCOPE_LEADERSHIP = frozenset(["g_all", "g_leadership"])
RESTRICTED_DOC = "doc_009"
RESTRICTED_DECISION = "dec_008"


# ---------------------------------------------------------------------------
# Permission — the property a bug in which is a security incident, not a defect
# ---------------------------------------------------------------------------


def test_restricted_document_invisible_to_unauthorised_scope(pg_store):
    hits = pg_store.evidence_search(
        "contribution margin floor brand wind-down criteria",
        frozenset(["g_all", "g_brand_vanya"]),
        limit=20,
    )
    assert RESTRICTED_DOC not in {u.doc_id for u, _ in hits}


def test_negative_control_restricted_document_visible_to_leadership(pg_store):
    """Without this, the test above passes even if retrieval returns nothing at
    all — which is how a permission test becomes decorative."""
    hits = pg_store.evidence_search(
        "contribution margin floor brand wind-down criteria",
        SCOPE_LEADERSHIP,
        limit=20,
    )
    assert RESTRICTED_DOC in {u.doc_id for u, _ in hits}


def test_restricted_decision_invisible_to_unauthorised_scope(pg_store):
    ids = {d["decision_id"] for d in pg_store.decisions(frozenset(["g_all", "g_vanya"]))}
    assert RESTRICTED_DECISION not in ids


def test_negative_control_restricted_decision_visible_to_leadership(pg_store):
    ids = {d["decision_id"] for d in pg_store.decisions(SCOPE_LEADERSHIP)}
    assert RESTRICTED_DECISION in ids


def test_empty_scope_returns_nothing_and_does_not_error(pg_store):
    """Fail closed. An empty scope is 'sees nothing', never 'sees everything'."""
    assert pg_store.evidence_search("supplier", frozenset(), limit=10) == []
    assert pg_store.decisions(frozenset()) == []
    assert pg_store.learnings(frozenset()) == []


def test_every_returned_evidence_unit_carries_a_non_empty_acl(pg_store):
    hits = pg_store.evidence_search("supplier extract launch", SCOPE_SOURCING, limit=20)
    assert hits, "expected results, otherwise this assertion is vacuous"
    for unit, _ in hits:
        assert unit.acl_groups, f"{unit.id} came back with an empty ACL"


# ---------------------------------------------------------------------------
# Hybrid retrieval — the lexical half must actually contribute
# ---------------------------------------------------------------------------


def test_lexical_half_of_hybrid_search_matches_a_natural_language_question(pg_store):
    """Regression test for a real defect.

    hybrid_search() used websearch_to_tsquery, which ANDs its terms: the question
    "Why did we stop using Meridian Botanicals?" became
    'stop' & 'use' & 'meridian' & 'botan' and matched 0 of 36 chunks. The lexical
    retriever contributed nothing and 'hybrid' search was silently dense-only.
    """
    question = "Why did we stop using Meridian Botanicals?"
    with pg_store._connect() as conn:
        matched = conn.execute(
            "SELECT count(*) FROM evidence_unit WHERE lexical @@ text_to_or_tsquery(%s)",
            (question,),
        ).fetchone()[0]
    assert matched > 0, "lexical retriever matches nothing — hybrid search is dense-only"


def test_retrieval_finds_the_supplier_escalation_document(pg_store):
    hits = pg_store.evidence_search(
        "Why did we stop using Meridian Botanicals?", SCOPE_SOURCING, limit=10
    )
    assert "doc_002" in {u.doc_id for u, _ in hits[:5]}


def test_scores_are_descending(pg_store):
    hits = pg_store.evidence_search("supplier lead time", SCOPE_SOURCING, limit=10)
    scores = [s for _, s in hits]
    assert scores == sorted(scores, reverse=True)


# ---------------------------------------------------------------------------
# Shape parity — where a second implementation quietly goes wrong
# ---------------------------------------------------------------------------


# Keys that exist in the JSON fixture, have no column in the PG18 schema, and are
# read by no code path. Named explicitly rather than hidden behind a loose
# assertion: if someone later adds a column or starts consuming one of these, the
# allowance is the place that says so. Verified unused by grep across
# backend/, tests/, eval/ and scripts/.
JSON_ONLY_DECISION_KEYS = {
    "_informed_by_note",   # an authoring comment, underscore-prefixed by convention
    "conflict_note",       # prose annotation on the SPF contradiction fixture
    "conflicts_with",      # contradiction detection derives this, never reads it
    "generalizes_to",      # the learning_source table is the authoritative edge
}
JSON_ONLY_LEARNING_KEYS = {
    "sensitivity",         # generalized_learning carries acl_groups, not a label
    "status",              # ratification is modelled by ratified_by/ratified_on
    # Read once, in seed_pg.py, purely to decide it has no column to go in.
    "practical_controls_that_followed",
}


def test_decision_dicts_have_the_same_keys_as_the_memory_store(store, pg_store):
    mem = {d["decision_id"]: d for d in store.decisions(SCOPE_LEADERSHIP)}
    pg = {d["decision_id"]: d for d in pg_store.decisions(SCOPE_LEADERSHIP)}
    common = mem.keys() & pg.keys()
    assert common
    for did in common:
        missing = set(mem[did]) - set(pg[did]) - JSON_ONLY_DECISION_KEYS
        assert not missing, f"{did}: PostgresStore is missing keys {sorted(missing)}"


# Every decision field the API actually puts on the wire, taken from _serialise()
# in main.py. This is the contract that matters: an unmapped key the response
# never references is an unused fixture annotation, but an unmapped key the
# serialiser reads becomes a null in the UI. Key-set equality cannot tell those
# apart, so this asserts the consumed contract directly.
API_DECISION_FIELDS = [
    "decision_id", "title", "brand_id", "domain", "decision", "rationale",
    "problem", "alternatives", "assumptions", "status", "confidence",
    "decided_on", "valid_from", "valid_until", "expected_outcome",
    "actual_outcome", "approver_id", "participants", "superseded_by",
    "source_documents",
]


def test_postgres_supplies_every_decision_field_the_api_serialises(pg_store):
    decisions = pg_store.decisions(SCOPE_LEADERSHIP)
    assert decisions
    for d in decisions:
        missing = [f for f in API_DECISION_FIELDS if f not in d]
        assert not missing, f"{d.get('decision_id')}: response fields missing {missing}"


def test_api_serialiser_reads_no_field_postgres_cannot_supply(pg_store):
    """Guards the allowance above from drifting.

    If someone adds `d.get("conflicts_with")` to _serialise(), the memory backend
    keeps working and the Postgres backend silently returns None — a divergence
    that shows up as a blank field in production and nowhere in the tests. This
    fails the moment that happens.
    """
    import re
    from pathlib import Path

    source = (Path("backend") / "app" / "main.py").read_text(encoding="utf-8")
    body = source[source.index("def _serialise") : source.index("@app.post")]
    read_keys = set(re.findall(r'd(?:\.get\(|\[)"([a-z_]+)"', body))
    assert read_keys, "expected to find field reads in _serialise"

    unsupplied = read_keys & JSON_ONLY_DECISION_KEYS
    assert not unsupplied, (
        f"_serialise now reads {sorted(unsupplied)}, which PostgresStore does not "
        f"supply — add the column and map it, or stop reading it"
    )


def test_temporal_fields_render_identically_across_backends(store, pg_store):
    """timestamptz normalises to UTC on write, discarding the authored offset. If
    the session timezone is not pinned, both backends agree on the instant and
    disagree on the date shown to the user — 14 November instead of 15."""
    mem = {d["decision_id"]: d for d in store.decisions(SCOPE_LEADERSHIP)}
    pg = {d["decision_id"]: d for d in pg_store.decisions(SCOPE_LEADERSHIP)}
    for did in mem.keys() & pg.keys():
        assert mem[did]["valid_from"] == pg[did]["valid_from"], did
        assert mem[did]["valid_until"] == pg[did]["valid_until"], did
        assert mem[did]["decided_on"] == pg[did]["decided_on"], did


def test_temporal_records_match_the_memory_store(store, pg_store):
    mem = {r.decision_id: r for r in store.temporal_records()}
    pg = {r.decision_id: r for r in pg_store.temporal_records()}
    assert sorted(mem) == sorted(pg)
    for did, m in mem.items():
        p = pg[did]
        assert (m.scope_key, m.valid_from, m.valid_until, m.status, m.superseded_by) == (
            p.scope_key, p.valid_from, p.valid_until, p.status, p.superseded_by
        ), did
        assert tuple(sorted(m.supersedes)) == tuple(sorted(p.supersedes)), did


def test_citations_match_the_memory_store(store, pg_store):
    """Stale-basis detection reads this. The two backends previously disagreed
    because one had the lineage hardcoded in Python."""
    assert store.citations() == pg_store.citations()


def test_reference_data_matches_the_memory_store(store, pg_store):
    assert sorted(store.people) == sorted(pg_store.people)
    assert sorted(store.brands) == sorted(pg_store.brands)
    assert {k: sorted(v) for k, v in store.group_members.items()} == {
        k: sorted(v) for k, v in pg_store.group_members.items()
    }
    assert store.stats() == pg_store.stats()


def test_learning_keys_match_the_json_corpus_shape(store, pg_store):
    mem = {g["learning_id"]: g for g in store.learnings(SCOPE_LEADERSHIP)}
    pg = {g["learning_id"]: g for g in pg_store.learnings(SCOPE_LEADERSHIP)}
    assert sorted(mem) == sorted(pg)
    for lid in mem:
        missing = set(mem[lid]) - set(pg[lid]) - JSON_ONLY_LEARNING_KEYS
        assert not missing, f"{lid}: missing {sorted(missing)}"


def test_decision_by_id_round_trips(pg_store):
    d = pg_store.decision_by_id("dec_001")
    assert d is not None
    assert d["superseded_by"] == "dec_002"
    assert [a["option"] for a in d["alternatives"]]
    assert pg_store.decision_by_id("dec_does_not_exist") is None


# ---------------------------------------------------------------------------
# Abstention
# ---------------------------------------------------------------------------


def test_query_term_coverage_distinguishes_known_from_unknown_topics(pg_store):
    known_matched, known_total = pg_store.query_term_coverage(
        "Why did we stop using Meridian Botanicals?"
    )
    unknown_matched, unknown_total = pg_store.query_term_coverage(
        "submarine procurement Antarctica"
    )
    assert known_matched > 0 and known_total > 0
    assert unknown_matched == 0, "corpus should have no memory of these words at all"


# ---------------------------------------------------------------------------
# End to end, through the agent graph
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "person,question,intent",
    [
        ("p_priya", "Why did we stop using Meridian Botanicals?", "decision_reconstruction"),
        ("p_dev", "Has another Think9 brand run a multi-SKU launch?", "cross_brand_precedent"),
        ("p_kavya", "Is the Solstice SPF 50 claim still valid?", "validity_check"),
    ],
)
def test_agent_graph_runs_on_postgres_with_the_same_intent(
    pg_store, store, llm, person, question, intent
):
    from app.agents.graph import run_query

    pg_state = run_query(question, person, pg_store, llm)
    mem_state = run_query(question, person, store, llm)

    assert pg_state.spec.intent == intent
    assert pg_state.spec.intent == mem_state.spec.intent
    assert pg_state.abstained == mem_state.abstained
    assert pg_state.confidence == mem_state.confidence


def test_postgres_never_loses_a_result_the_memory_store_finds(pg_store, store, llm):
    """The direction that matters. Extra results are a ranking difference between
    BM25 and cover-density; a MISSING result is a retrieval regression."""
    from app.agents.graph import run_query

    for person, question in [
        ("p_priya", "Why did we stop using Meridian Botanicals?"),
        ("p_kavya", "Is the Solstice SPF 50 claim still valid?"),
        ("p_vikram", "What is our contribution margin floor and brand wind-down criteria?"),
    ]:
        mem_state = run_query(question, person, store, llm)
        pg_state = run_query(question, person, pg_store, llm)

        mem_docs = {c.doc_id for c in mem_state.citations}
        pg_docs = {c.doc_id for c in pg_state.citations}
        assert mem_docs <= pg_docs, (
            f"{person}/{question}: postgres lost {sorted(mem_docs - pg_docs)}"
        )

        mem_decs = {d["decision_id"] for d in mem_state.decisions}
        pg_decs = {d["decision_id"] for d in pg_state.decisions}
        assert mem_decs <= pg_decs, (
            f"{person}/{question}: postgres lost {sorted(mem_decs - pg_decs)}"
        )


def test_abstains_on_a_topic_the_corpus_has_never_discussed(pg_store, llm):
    from app.agents.graph import run_query

    state = run_query(
        "What is our policy on submarine procurement in Antarctica?",
        "p_dev",
        pg_store,
        llm,
    )
    assert state.abstained is True


# ---------------------------------------------------------------------------
# Backend selection
# ---------------------------------------------------------------------------


def test_get_store_returns_postgres_when_configured(monkeypatch):
    from app.store import PostgresStore, get_store
    from conftest import PG_DSN

    monkeypatch.setenv("STORE_BACKEND", "postgres")
    monkeypatch.setenv("DATABASE_URL", PG_DSN)
    assert isinstance(get_store(), PostgresStore)


def test_get_store_raises_rather_than_falling_back_to_memory(monkeypatch):
    """A silent downgrade to the in-memory store would be invisible precisely when
    it matters: the two behave identically and secure data differently."""
    from app.store import get_store

    monkeypatch.setenv("STORE_BACKEND", "postgres")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        get_store()


def test_get_store_rejects_an_unknown_backend(monkeypatch):
    from app.store import get_store

    monkeypatch.setenv("STORE_BACKEND", "mysql")
    with pytest.raises(ValueError, match="Unknown STORE_BACKEND"):
        get_store()
