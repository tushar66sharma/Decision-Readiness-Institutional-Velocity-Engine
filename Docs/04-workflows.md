# 04 — Workflows

Eight workflows, traced end to end. Each uses the prototype's seeded synthetic data so the
trace is concrete rather than illustrative.

The common spine:

```text
User → API → Orchestrator → Retrieval → Tools → Evidence
     → Reasoning → Validation → [Human Review] → Response → Memory Update
```

Not every workflow touches every stage. Where a stage is skipped, we say why — a design that
runs every stage unconditionally is wasting latency and money.

---

## Workflow 1 — "Why did we make this decision?"

**Query:** *"Why did Vanya stop using Meridian Botanicals?"* — asked by Priya Raghavan (Sourcing)

| Stage | What happens |
|---|---|
| **Query Understanding** (LLM) | → `{intent: decision_reconstruction, entities: [Vanya, Meridian Botanicals], domain: sourcing, as_of: now}` |
| **Permission** (det.) | Priya ∈ `g_sourcing`, `g_leadership` → scope includes Vanya sourcing records |
| **Retrieval planning** (rules) | `decision_reconstruction` → structured lookup weighted heavily; lexical high (proper noun "Meridian"); dense moderate |
| **Retrieval** | Structured: `dec_001`, `dec_002`. Lexical: doc_001, doc_002, doc_011 (Slack). Dense: adds nothing new — expected, since the query is entity-anchored |
| **Fusion** | RRF over three lists; `dec_002` ranks first |
| **Graph expansion** (det.) | Recursive CTE → `dec_002 wasRevisionOf dec_001`; evidence fan-out; forward link to `dec_007` |
| **Temporal validation** (det.) | `dec_002` authoritative as of now; `dec_001` labelled superseded **before** the LLM sees either |
| **Contradiction** | Candidate detection finds no conflicting pair → **node skipped entirely** |
| **Synthesis** (LLM) | Citation-constrained decision card |
| **Confidence** | High — ratified record, 2 source documents, outcome recorded |
| **Human review** | Not required — read-only, routine, high confidence |

**What makes this more than search:** the answer includes the three *rejected* alternatives
and why, the assumption that failed (`lead time holds near 21 days`), and the recorded
outcome. None of that is retrievable by ranking documents.

---

## Workflow 2 — "Did we already solve this somewhere else?"

**Query:** *"Has another Think9 brand run a multi-SKU launch?"* — asked by Dev Sharma
(Brewhaus, joined six days ago)

| Stage | What happens |
|---|---|
| **Query Understanding** | → `{intent: cross_brand_precedent, entities: [multi-SKU launch], asking_brand: brewhaus}` |
| **Permission** | Dev ∈ `g_brewhaus` → Brewhaus + portfolio tier. **Vanya's `brand_confidential` records are out of scope** |
| **Retrieval** | Portfolio tier: `gl_001`. Note: `dec_006` (Vanya) is `public_internal`, so it is in scope here — but if it had been brand-confidential, only the generalized learning would surface |
| **Graph expansion** | `gl_001 derived_from dec_006`; outcome `doc_007` |
| **Cross-brand agent** | Computes the **context-difference panel**: channel (quick-commerce vs marketplace), category (beverages vs hair care), budget (Rs 6L ÷ 4 SKUs = Rs 1.5L/SKU vs the Rs 1.4L threshold Vanya estimated and never validated) |
| **Synthesis** | Pattern + conditions it held under + **what did not transfer** + evidence strength |
| **Confidence** | **Low** — `gl_001` carries `evidence_strength: low`, `n=1, no counterfactual` |
| **Human review** | Not required to *read*; the recommendation explicitly declines to tell Dev what to do |

**The critical behaviour:** the system does **not** say "Vanya used a hero SKU, so you
should too." It says the pattern held under stated conditions, names three material
differences in Dev's situation, flags that the second-SKU assumption *failed*, and surfaces
the unvalidated Rs 1.4L threshold as an open question. Szulanski's causal-ambiguity barrier is
attacked directly by shipping the *reasoning*, not the conclusion.

---

## Workflow 3 — "What happened when we tried this before?"

**Query:** *"What happened with the Vanya hero-SKU launch?"*

Retrieval is anchored on `dec_006`, then **outcome-first** assembly: `actual_outcome` and the
retro document `doc_007` are ranked above the original decision, because the question is
about consequence, not intent.

The response leads with what happened, then separates:

- **What worked** — payback week 11; creative readability ~9 days per test
- **What failed** — the sequencing-compounds assumption; shampoo did not inherit the hero
  SKU's conversion rate
- **What was never validated** — the Rs 1.4L/SKU readability threshold
- **The honest caveat, carried from the source** — one measured arm, no counterfactual

**Design note:** experiments whose outcome contradicts the expectation are ranked *higher*,
not lower. A memory system that surfaces successes preferentially is a marketing tool, not an
institutional memory.

---

## Workflow 4 — "Is this decision still valid?"

**This is the differentiator workflow.** No document-search product answers it.

**Query:** *"Is the Solstice SPF 50 claim still valid?"* — asked by Kavya Iyer (Brand, Solstice)

| Stage | What happens |
|---|---|
| **Query Understanding** | → `{intent: validity_check, entities: [Solstice, SPF 50 claim], domain: legal}` |
| **Retrieval** | `dec_005` (the pack-copy approval), plus policy records `dec_003` and `dec_004` |
| **Graph expansion** (det.) | `dec_005` cites claims standard **v1** (`dec_003`). Recursive CTE: `dec_004 wasRevisionOf dec_003` |
| **Temporal validation** (det.) | `dec_003` valid until **2025-06-29**. `dec_005` was decided **2026-01-19** — *seven months after its own basis was superseded* |
| **Contradiction** | Candidate pair found deterministically (same scope, differing outcome, non-overlapping validity). LLM **assesses** and confirms it is genuine |
| **Confidence** | Low on the underlying decision; **high** on the detection itself |
| **Human review** | **REQUIRED — legal domain.** Routed to Neha Kulkarni |

**Response shape:**

> **No — this decision rests on a superseded standard.**
> `dec_005` (19 Jan 2026) approved "Clinically proven SPF 50 protection" on ingredient-level
> substantiation, citing the Think9 claims standard of April 2024.
> That standard was **superseded on 30 June 2025** by v2, which requires a finished-formulation
> study and states there is **no ingredient-level route for an SPF number**.
> v2 also required affected v1-era pack copy to be re-reviewed before the next print run.
> **Routed to Legal (Neha Kulkarni) for review. This system flags; it does not adjudicate.**

**Why the architecture makes this possible.** Three deterministic properties, none of which a
relevance-ranked search can supply: a **validity interval** on the policy, a **supersession
edge**, and a **citation link** from the decision to the policy it relied on. And note the
`what_did_not_happen` detail the record preserves — the source document ends *"no response
received from Legal; proceeded to print."* The failure was visible at the time and nobody
could see it.

---

## Workflow 5 — "What did Brand A learn that Brand B can use?"

The **write path** for cross-brand transfer. Runs asynchronously, not at query time.

```text
dec_006 outcome recorded (doc_007, Aug 2025)
   → Generalization Agent proposes gl_001:
        · strip brand and product identifiers
        · reduce to pattern + the CONDITIONS under which it held
        · record what did NOT transfer
        · grade evidence_strength from sample size → low (n=1)
   → HUMAN RATIFICATION  ← mandatory, no exceptions
        ratified_by: p_ananya (Insights), 2025-09-02
   → published to portfolio tier, ACL g_all
   → retrievable by any brand, always with the context-difference panel
```

**Why ratification is non-negotiable here.** A generalization is an *abstraction claim* —
"this held because of X, not Y." Getting that wrong propagates a false lesson to 29 other
brands. It is precisely the class of judgment that must not be automated.

**What never crosses the boundary:** raw brand-confidential records, supplier names, unit
costs, contract terms, and anything unratified.

---

## Workflow 6 — "These two documents contradict each other"

Runs as a **background sweep**, not only on query.

**Deterministic candidate detection** (cheap, runs over the whole corpus):

```sql
-- same scope, overlapping validity, differing outcome
SELECT a.decision_id, b.decision_id
FROM decision a JOIN decision b
  ON a.scope_key = b.scope_key
 AND a.valid_range && b.valid_range
 AND a.decision_id < b.decision_id
WHERE a.status = 'active' AND b.status = 'active';
```

Plus a second detector for the `dec_005` case: decisions whose cited policy has been
superseded since the decision was taken.

**LLM assessment** runs *only* on the candidate set — typically a handful of pairs, not the
corpus. This is the cost-control pattern: expensive judgment applied to a cheap-to-compute
shortlist.

**Outcome:** confirmed conflicts are written as a `conflicts_with` edge and routed to the
domain owner. Status becomes `disputed` — visible in every response that surfaces the record.
The system never silently picks a winner.

---

## Workflow 7 — "Recommend an approach based on previous decisions"

**Query:** *"How should we approach the Brewhaus October launch?"*

This is the highest-risk workflow, because it is the one most likely to be over-trusted.

| Stage | Behaviour |
|---|---|
| Retrieval | Precedent (`gl_001`), the originating decision and its outcome, plus current constraints |
| Reasoning | Assemble options **with** the conditions under which each held |
| **Confidence** | Bounded by the **weakest** evidence in the chain — `gl_001` is `low` (n=1), so the recommendation cannot exceed low |
| **Human review** | Required if the decision is a one-way door (Bezos Type 1) or above an impact threshold |

**Guardrails, stated as behaviour:**

- The recommendation **must** name the conditions under which the precedent held, and how the
  current situation differs
- It **must** surface the unvalidated assumption (the Rs 1.4L threshold) rather than quietly
  reusing it
- It **must not** present a single option as the answer when evidence strength is low
- It **must** abstain if the evidence floor is not met

**Anti-automation-bias design:** the recommendation is rendered as *"here is what the
organization has learned and where it does not apply,"* never as *"do X."* The named human
remains the decision-maker, which is both correct and legally safer.

---

## Workflow 8 — "Create or update institutional memory after a meeting"

The **write path**, and the workflow that determines whether the whole system survives
contact with reality.

```text
Meeting transcript / notes ingested
   → parse · PII scan · injection scan · chunk · ACL-project · embed
   → Decision Extraction Agent (LLM Map-Reduce: one sandboxed sub-agent per document,
     constrained structured output — a poisoned document is contained to its own sandbox)
   → candidate DecisionRecord, status = PROVISIONAL, with extraction_confidence + citations
   → routed to the ACCOUNTABLE OWNER (never a shared queue)
   → owner: accept | edit-then-accept | reject | escalate
   → accepted → status = ACTIVE, enters retrieval
   → rejected → discarded, logged as extraction training signal
   → the EDIT DIFF is the highest-value feedback signal we collect
```

### The design constraints that make this sustainable

Drawn from the ADR practice literature and from why KM systems historically fail:

1. **Ratification must cost seconds.** One-click accept from Slack. If it takes five minutes,
   nobody does it, memory goes stale, and the system becomes a document graveyard — the
   single most common KM failure mode.
2. **Route to a person, never a queue.** Unowned queues are where records go to die.
3. **Silence is not consent.** Unratified records remain `provisional` and are visibly
   labelled as such in *every* response. The seeded corpus contains the counter-example:
   *"no response received from Legal; proceeded to print."* We must not automate that pattern.
4. **Rejection is productive.** A rejected record keeps its reason — following AWS's ADR
   guidance, *"to prevent future discussions on the same topic."*
5. **Records are immutable once accepted.** A change is a new record that visibly supersedes
   the old. Nothing decays quietly.

---

## Cross-cutting: what every workflow does

| Always | Never |
|---|---|
| Permission resolution before retrieval, fail closed | Post-filter results after retrieval |
| Temporal validation before synthesis | Pass a superseded record and its replacement to the model together |
| Every claim linked to a retrievable evidence unit | Render an uncited assertion with a disclaimer — it is suppressed |
| Immutable audit write | Auto-render markdown images or external links |
| Abstain below the evidence floor | Fabricate to fill a gap |

---

**Next:** [`05-architecture-diagrams.md`](05-architecture-diagrams.md) — the ten diagrams and
what each one is arguing.
