"""The query orchestrator — an explicit state machine.

Eight nodes, one conditional branch. Written with a LangGraph-shaped contract
(`node(state) -> partial state patch`, plus pure router functions) so migrating to a
framework later is mechanical — but we do not take the dependency for a fixed DAG.

Node types are marked in each docstring. The deterministic/LLM boundary is the point:
permission filtering, temporal resolution, supersession traversal, fusion and citation
linkage are ALL deterministic. The model is used only where judgment is required.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal

from ..security.permissions import (
    Principal,
    allowed_scope,
    assert_no_leak,
    resolve_principal,
)
from ..retrieval.fusion import tokenize
from ..store import EvidenceUnit, InMemoryStore
from ..temporal import (
    find_stale_basis,
    predecessors,
    resolve_authoritative,
    supersession_chain,
)

Intent = Literal[
    "decision_reconstruction",
    "cross_brand_precedent",
    "outcome_lookup",
    "validity_check",
    "contradiction_check",
    "recommendation",
    "general",
]


@dataclass
class QuerySpec:
    """The typed output of query understanding."""

    raw: str
    intent: Intent = "general"
    entities: list[str] = field(default_factory=list)
    brand: str | None = None
    domain: str | None = None
    as_of_valid: datetime | None = None
    as_of_recorded: datetime | None = None


@dataclass
class Citation:
    evidence_id: str
    doc_id: str
    doc_title: str
    snippet: str


@dataclass
class State:
    """Carried through every node. Also the audit record."""

    question: str
    person_id: str
    spec: QuerySpec | None = None
    scope: frozenset[str] = frozenset()
    evidence: list[tuple[EvidenceUnit, float]] = field(default_factory=list)
    decisions: list[dict] = field(default_factory=list)
    learnings: list[dict] = field(default_factory=list)
    lineage: list[dict] = field(default_factory=list)
    contradictions: list[dict] = field(default_factory=list)
    citations: list[Citation] = field(default_factory=list)
    answer: str = ""
    confidence: Literal["high", "medium", "low", "none"] = "none"
    needs_human_review: bool = False
    review_reason: str = ""
    abstained: bool = False
    trace: list[str] = field(default_factory=list)

    def log(self, node: str, msg: str) -> None:
        self.trace.append(f"[{node}] {msg}")


# Evidence floor. Below this we abstain rather than answer thinly.
MIN_EVIDENCE = 1
DOMAINS = ("sourcing", "legal", "product", "marketing", "pricing", "ops", "org")


# --------------------------------------------------------------------------
# 1. Query Understanding  <<LLM in production; deterministic rules in mock mode>>
# --------------------------------------------------------------------------

_INTENT_PATTERNS: list[tuple[Intent, re.Pattern[str]]] = [
    ("validity_check", re.compile(r"\b(still valid|still current|still authoritative|out of date|outdated|superseded)\b", re.I)),
    # NOTE: this pattern originally required the literal phrase "another brand",
    # so "Has another Think9 brand run this?" — with the company name in between —
    # silently fell through to `general`. Allow intervening words between the
    # determiner and "brand".
    (
        "cross_brand_precedent",
        re.compile(
            r"\b(?:another|other|different|any)\b[\w\s'-]{0,20}\bbrands?\b"
            r"|\b(?:elsewhere|precedent|someone else|solved this|done this before)\b"
            r"|\bacross\s+(?:the\s+)?(?:portfolio|brands)\b",
            re.I,
        ),
    ),
    ("outcome_lookup", re.compile(r"\b(what happened|how did it go|outcome|result of|when we tried)\b", re.I)),
    ("contradiction_check", re.compile(r"\b(contradict|conflict|inconsist|disagree)\b", re.I)),
    ("recommendation", re.compile(r"\b(should we|recommend|what should|how should|advise)\b", re.I)),
    ("decision_reconstruction", re.compile(r"\b(why did|why do|why was|reason|rationale|what did we decide|decide)\b", re.I)),
]


def node_query_understanding(state: State, store: InMemoryStore, llm: Any) -> dict:
    """Parse natural language into a typed QuerySpec.

    Genuine LLM territory — natural-language ambiguity. In mock mode a deterministic
    rule set stands in so tests are reproducible.

    Failure mode: over-narrowing a vague query. Guardrail: on any failure we fall back
    to `general` intent with no filters, which widens rather than narrows. This node
    never blocks the pipeline.
    """
    q = state.question
    spec = QuerySpec(raw=q)

    for intent, pattern in _INTENT_PATTERNS:
        if pattern.search(q):
            spec.intent = intent
            break

    lowered = q.lower()
    for brand_id, brand in store.brands.items():
        if brand_id in lowered or brand["name"].lower() in lowered:
            spec.brand = brand_id
            break

    for d in DOMAINS:
        if d in lowered:
            spec.domain = d
            break
    if spec.domain is None and re.search(r"\b(claim|legal|complian|regulat)\w*", lowered):
        spec.domain = "legal"
    if spec.domain is None and re.search(r"\b(supplier|sourcing|vendor|procure)\w*", lowered):
        spec.domain = "sourcing"

    # Proper-noun-ish entities. Crude on purpose: the LLM path does this properly,
    # and over-engineering the fallback would obscure which path is being tested.
    spec.entities = re.findall(r"\b[A-Z][a-zA-Z]{2,}\b", q)

    m = re.search(r"\b(?:as of|in|during)\s+((?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4})", q, re.I)
    if m:
        try:
            spec.as_of_valid = datetime.strptime(m.group(1).title(), "%B %Y").replace(tzinfo=timezone.utc)
        except ValueError:
            pass

    state.log("query_understanding", f"intent={spec.intent} brand={spec.brand} domain={spec.domain}")
    return {"spec": spec}


# --------------------------------------------------------------------------
# 2. Permission Resolution  <<DETERMINISTIC — never skipped, fail closed>>
# --------------------------------------------------------------------------

def node_permission(state: State, store: InMemoryStore, llm: Any) -> dict:
    """Resolve the caller's readable scope.

    NEVER skipped. Fails closed. The resulting scope is pushed into every retrieval
    predicate rather than applied to results afterwards.
    """
    principal: Principal = resolve_principal(state.person_id, store.group_members)
    scope = allowed_scope(principal)
    state.log("permission", f"person={principal.person_id} scope={sorted(scope)}")
    return {"scope": scope}


# --------------------------------------------------------------------------
# 3. Retrieval Planning  <<RULES — an LLM here buys nothing>>
# --------------------------------------------------------------------------

def node_retrieval_planning(state: State, store: InMemoryStore, llm: Any) -> dict:
    """Map intent to a retriever mix.

    Deliberately a lookup table. Entity-anchored queries lean lexical (proper nouns
    are where dense retrieval fails — BEIR: DPR at -47.7% vs BM25 zero-shot);
    conceptual queries lean dense.
    """
    spec = state.spec
    assert spec is not None
    plan = {
        "decision_reconstruction": {"w_lexical": 1.4, "w_dense": 0.8, "limit": 12},
        "cross_brand_precedent": {"w_lexical": 0.8, "w_dense": 1.4, "limit": 14},
        "outcome_lookup": {"w_lexical": 1.0, "w_dense": 1.2, "limit": 12},
        "validity_check": {"w_lexical": 1.3, "w_dense": 0.9, "limit": 12},
        "contradiction_check": {"w_lexical": 1.0, "w_dense": 1.0, "limit": 16},
        "recommendation": {"w_lexical": 0.9, "w_dense": 1.3, "limit": 16},
        "general": {"w_lexical": 1.0, "w_dense": 1.0, "limit": 12},
    }[spec.intent]
    state.log("retrieval_planning", f"plan={plan}")
    return {"_plan": plan}


# --------------------------------------------------------------------------
# 4. Evidence Retrieval  <<HYBRID — predicates applied inside, not after>>
# --------------------------------------------------------------------------

def node_retrieval(state: State, store: InMemoryStore, llm: Any, plan: dict) -> dict:
    """Hybrid retrieval. Permission and temporal predicates are applied INSIDE each
    retriever, never to the result set afterwards."""
    spec = state.spec
    assert spec is not None

    evidence = store.evidence_search(
        query=spec.raw,
        scope=state.scope,
        limit=plan["limit"],
        brand=spec.brand if spec.intent != "cross_brand_precedent" else None,
        as_of=spec.as_of_valid,
        w_lexical=plan["w_lexical"],
        w_dense=plan["w_dense"],
    )
    decisions = store.decisions(state.scope)

    # Generalized learnings are permission-filtered by the store, but permission is
    # not relevance. Surfacing every readable learning on every query put an
    # unrelated launch-strategy pattern inside a legal-validity answer — noise that
    # actively erodes trust in a system whose value proposition is trustworthiness.
    #
    # Gate on intent first (precedent/recommendation queries are what learnings are
    # FOR), then require genuine term overlap.
    learnings_in_scope = store.learnings(state.scope)
    if spec.intent in ("cross_brand_precedent", "recommendation", "outcome_lookup"):
        q_terms = {t for t in tokenize(spec.raw) if len(t) > 3}
        learnings = []
        for g in learnings_in_scope:
            blob = set(tokenize(f"{g['title']} {g['pattern']}"))
            if len(q_terms & blob) >= 2:
                learnings.append(g)
        # A precedent query with no term overlap still deserves the best available
        # pattern rather than silence — but only for the intents that asked for one.
        if not learnings and spec.intent == "cross_brand_precedent":
            learnings = learnings_in_scope
    else:
        learnings = []

    # Defence in depth. The filters above should make this unreachable — which is
    # precisely why it is asserted.
    assert_no_leak([{"id": u.id, "acl_groups": u.acl_groups} for u, _ in evidence], state.scope)
    assert_no_leak(decisions, state.scope)

    state.log("retrieval", f"evidence={len(evidence)} decisions={len(decisions)} learnings={len(learnings)}")
    return {"evidence": evidence, "decisions": decisions, "learnings": learnings}


# --------------------------------------------------------------------------
# 5. Context Reconstruction  <<DETERMINISTIC assembly + LLM narration>>
# --------------------------------------------------------------------------

def node_context_reconstruction(state: State, store: InMemoryStore, llm: Any) -> dict:
    """Assemble the relevant decisions and their lineage.

    Must NOT invent a decision that was never ratified. Assembly is deterministic;
    only narration is generative.
    """
    spec = state.spec
    assert spec is not None

    # Anchor decisions to the TOP-RANKED evidence only, not the whole result set.
    #
    # Hybrid retrieval always returns something — BM25 and dense both produce a
    # ranked list regardless of how weak the match is. Using every returned doc
    # meant that any decision sourced from any in-scope document became "relevant",
    # which surfaced an unrelated legal contradiction on nearly every query.
    # Presence in the result set is not evidence of relevance; rank is.
    ANCHOR_TOP_N = 6
    anchors = [u.doc_id for u, _ in state.evidence[:ANCHOR_TOP_N]]
    doc_ids = set(anchors)
    # Best (lowest) retrieval position each document reached, used to ORDER the
    # decisions below. Anchoring already decides *which* decisions are relevant;
    # without this, the order they are presented in is `state.decisions` order,
    # which is decision_id order — so dec_006 outranked dec_008 for "what is our
    # contribution margin floor?" because 6 < 8, not because it was a better
    # answer. The margin-floor decision was the second card on the page and a
    # reader testing the permission boundary reported seeing the wrong result.
    # Filtering by rank and then discarding the rank is most of a bug.
    anchor_rank = {}
    for position, doc_id in enumerate(anchors):
        anchor_rank.setdefault(doc_id, position)

    relevant: list[dict] = []

    for d in state.decisions:
        if spec.brand and d.get("brand_id") not in (spec.brand, None):
            continue
        # NOTE: the inferred `domain` is deliberately NOT a hard filter here.
        # Domain is guessed from query wording, and cross-domain dependencies are
        # exactly what this system exists to surface: "Is the SPF claim still valid?"
        # reads as `legal`, but the decision at issue (dec_005) is a *marketing*
        # decision that rests on a legal policy. Hard-filtering by inferred domain
        # dropped it and hid the contradiction entirely.
        # Top-ranked retrieval evidence is a stronger signal than a regex guess, so
        # anchored decisions are kept regardless of domain.
        if set(d.get("source_documents") or []) & doc_ids:
            relevant.append(d)

    if not relevant:
        # Fallback for entity-named queries whose evidence chunks did not surface.
        #
        # This was originally "any query token longer than 3 chars appears in the
        # decision text", which was far too loose — the interrogative "what" matched
        # a legal policy record and defeated abstention entirely. We now require
        # either a named-entity hit or at least two distinct content terms.
        entity_terms = {e.lower() for e in spec.entities if len(e) > 3}
        content_terms = {t for t in tokenize(spec.raw) if len(t) > 3}

        for d in state.decisions:
            blob = f"{d['title']} {d['decision']} {d['rationale']}".lower()
            if entity_terms & set(tokenize(blob)):
                relevant.append(d)
                continue
            if len(content_terms & set(tokenize(blob))) >= 2:
                relevant.append(d)

    citations = [
        Citation(
            evidence_id=u.id,
            doc_id=u.doc_id,
            doc_title=u.doc_title,
            snippet=u.content[:220].replace("\n", " ").strip(),
        )
        for u, _ in state.evidence[:6]
    ]

    # Order by how strongly each decision is anchored: the best rank any of its
    # source documents reached in retrieval. Decisions that arrived via the
    # entity/term fallback have no anchor and sort last. decision_id breaks ties,
    # so ordering stays deterministic and the golden cases remain reproducible.
    def anchor_position(d: dict) -> tuple[int, str]:
        positions = [
            anchor_rank[doc]
            for doc in (d.get("source_documents") or [])
            if doc in anchor_rank
        ]
        return (min(positions) if positions else ANCHOR_TOP_N, d["decision_id"])

    relevant.sort(key=anchor_position)

    state.log("context_reconstruction", f"relevant_decisions={[d['decision_id'] for d in relevant]}")
    return {"decisions": relevant, "citations": citations}


# --------------------------------------------------------------------------
# 6. Temporal Validation  <<DETERMINISTIC — never skipped>>
# --------------------------------------------------------------------------

def node_temporal(state: State, store: InMemoryStore, llm: Any) -> dict:
    """Resolve which record is authoritative, and label superseded ones BEFORE the
    model sees them.

    The EMNLP 2024 knowledge-conflicts survey shows LLMs handle inter-context
    contradiction unreliably. So we never hand the model a superseded record and its
    replacement together and hope — authority is resolved here, deterministically.
    """
    records = store.temporal_records()
    now = datetime.now(timezone.utc)
    spec = state.spec
    assert spec is not None

    as_of_valid = spec.as_of_valid or now
    as_of_recorded = spec.as_of_recorded or now

    lineage: list[dict] = []
    for d in state.decisions:
        scope_key = f"{d.get('brand_id') or 'portfolio'}:{d['domain']}"
        auth = resolve_authoritative(records, scope_key, as_of_valid, as_of_recorded)
        chain = supersession_chain(records, d["decision_id"])
        prior = predecessors(records, d["decision_id"])
        lineage.append(
            {
                "decision_id": d["decision_id"],
                "scope_key": scope_key,
                "is_authoritative_now": bool(auth and auth.decision_id == d["decision_id"]),
                "authoritative_id": auth.decision_id if auth else None,
                "chain": [c.decision_id for c in chain],
                "supersedes": [p.decision_id for p in prior],
                "status": d.get("status"),
            }
        )

    state.log(
        "temporal",
        f"as_of_valid={as_of_valid.date()} as_of_recorded={as_of_recorded.date()} "
        f"authoritative={[l['decision_id'] for l in lineage if l['is_authoritative_now']]}",
    )
    return {"lineage": lineage}


# --------------------------------------------------------------------------
# 7. Contradiction Assessment  <<DETERMINISTIC detection + LLM assessment>>
# --------------------------------------------------------------------------

def node_contradiction(state: State, store: InMemoryStore, llm: Any) -> dict:
    """Deterministic candidate detection; LLM assesses only the candidates.

    Skipped entirely when there are no candidates — this keeps the expensive,
    nondeterministic step off the whole corpus.
    """
    records = store.temporal_records()
    stale = find_stale_basis(records, store.citations())
    ids = {d["decision_id"] for d in state.decisions}

    found: list[dict] = []
    for dec_id, cited_id, superseding_id in stale:
        # The SUBJECT of the contradiction must itself be relevant to this query.
        #
        # This previously also fired when the *cited* policy happened to be in the
        # result set (`or cited_id in ids`). Because a legal standard is textually
        # similar to many queries, that surfaced the same SPF contradiction on
        # unrelated questions — margin floor, launch planning, everything. A
        # contradiction alert that appears on every query trains users to ignore it,
        # which is worse than not having one.
        if dec_id not in ids:
            continue
        dec = store.decision_by_id(dec_id)
        cited = store.decision_by_id(cited_id)
        sup = store.decision_by_id(superseding_id)
        if not (dec and cited and sup):
            continue
        found.append(
            {
                "type": "superseded_basis",
                "decision_id": dec_id,
                "decision_title": dec["title"],
                "decided_on": dec["decided_on"],
                "cited_id": cited_id,
                "cited_title": cited["title"],
                "cited_valid_until": cited.get("valid_until"),
                "superseding_id": superseding_id,
                "superseding_title": sup["title"],
                "superseding_from": sup.get("valid_from"),
                "severity": "high" if dec.get("domain") == "legal" or sup.get("domain") == "legal" else "medium",
            }
        )

    if not found:
        state.log("contradiction", "no candidate pairs — node skipped")
    else:
        state.log("contradiction", f"candidates={[f['decision_id'] for f in found]}")
    return {"contradictions": found}


# --------------------------------------------------------------------------
# 8. Synthesis, Confidence & Review Routing  <<LLM + RULES>>
# --------------------------------------------------------------------------

def _confidence(state: State) -> Literal["high", "medium", "low", "none"]:
    """Confidence is bounded by the WEAKEST link in the evidence chain."""
    if not state.evidence and not state.decisions:
        return "none"
    if state.contradictions:
        return "low"

    ratified = [d for d in state.decisions if d.get("status") in ("active", "superseded")]
    if not ratified:
        return "low"

    # A low-strength generalized learning caps the whole answer.
    if any(g.get("evidence_strength") == "low" for g in state.learnings):
        return "low"
    if any(d.get("status") == "provisional" for d in state.decisions):
        return "low"
    if any(d.get("confidence") == "high" for d in ratified) and len(state.evidence) >= 3:
        return "high"
    return "medium"


def node_synthesis(state: State, store: InMemoryStore, llm: Any) -> dict:
    """Produce a citation-constrained answer, then route for review if required.

    Guardrails: no tool access, no network egress from this node. Uncited claims are
    suppressed rather than shown with a disclaimer.
    """
    # Abstention gate.
    #
    # Counting retrieved units is NOT sufficient: dense retrieval always returns
    # some cosine similarity, so a count-based floor can never fire. The real
    # question is whether the organization has any memory of these words at all.
    # A vocabulary test is defensible and corpus-independent, where an arbitrary
    # fused-score threshold would not be — fused scores are not calibrated.
    matched_terms, total_terms = store.query_term_coverage(state.question)
    no_topical_anchor = total_terms > 0 and matched_terms == 0

    if no_topical_anchor or (len(state.evidence) < MIN_EVIDENCE and not state.decisions):
        why = (
            "no query term appears anywhere in institutional memory"
            if no_topical_anchor
            else "below evidence floor"
        )
        state.log("synthesis", f"{why} — ABSTAIN")
        return {
            "abstained": True,
            "confidence": "none",
            "answer": (
                "I don't have enough evidence in institutional memory to answer this.\n\n"
                "This is a real answer, not a failure: fabricating a decision that was "
                "never recorded would be worse than saying so.\n\n"
                "Suggested next step: ask the domain owner, and record the outcome so "
                "the next person doesn't hit this gap."
            ),
            "needs_human_review": False,
        }

    confidence = _confidence(state)

    needs_review = False
    reason = ""
    if state.contradictions:
        needs_review = True
        reason = "Contradiction detected — routed to the domain owner. The system flags; it does not adjudicate."
    elif any(d.get("domain") == "legal" for d in state.decisions):
        needs_review = True
        reason = "Legal domain — conclusions require human legal review."
    elif confidence == "low":
        needs_review = True
        reason = "Low confidence — evidence is thin or the underlying learning is weak (n=1)."

    provider_note = ""
    if getattr(llm, "name", "mock") == "mock":
        provider_note = "deterministic mode — answer assembled from retrieved evidence only"

    state.log("synthesis", f"confidence={confidence} review={needs_review} ({provider_note})")
    return {
        "confidence": confidence,
        "needs_human_review": needs_review,
        "review_reason": reason,
        "abstained": False,
    }


# --------------------------------------------------------------------------
# Orchestrator
# --------------------------------------------------------------------------

def run_query(question: str, person_id: str, store: InMemoryStore, llm: Any) -> State:
    """Execute the state machine. Linear with one early exit — that is the whole
    topology, which is exactly why it does not need a framework."""
    state = State(question=question, person_id=person_id)

    state.spec = node_query_understanding(state, store, llm)["spec"]

    perm = node_permission(state, store, llm)
    state.scope = perm["scope"]
    if not state.scope:
        state.abstained = True
        state.answer = "No accessible scope for this identity."
        return state

    plan = node_retrieval_planning(state, store, llm)["_plan"]

    r = node_retrieval(state, store, llm, plan)
    state.evidence, state.decisions, state.learnings = r["evidence"], r["decisions"], r["learnings"]

    c = node_context_reconstruction(state, store, llm)
    state.decisions, state.citations = c["decisions"], c["citations"]

    state.lineage = node_temporal(state, store, llm)["lineage"]
    state.contradictions = node_contradiction(state, store, llm)["contradictions"]

    s = node_synthesis(state, store, llm)
    state.confidence = s["confidence"]
    state.needs_human_review = s["needs_human_review"]
    state.review_reason = s.get("review_reason", "")
    state.abstained = s["abstained"]
    if s.get("answer"):
        state.answer = s["answer"]

    if state.abstained:
        # An abstention must carry NO substantive payload. Retrieval runs before the
        # abstention decision, so weakly-matched decisions can still be sitting in
        # state — and shipping them in the response would contradict the abstention
        # itself. The UI only renders the abstain card, but the API is a contract too:
        # "I don't have enough evidence" must not arrive alongside evidence.
        state.decisions = []
        state.learnings = []
        state.contradictions = []
        state.citations = []
        state.log("synthesis", "abstained — cleared decisions/learnings/citations")

    return state
