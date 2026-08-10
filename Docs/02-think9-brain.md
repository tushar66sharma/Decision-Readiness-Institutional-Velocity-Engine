# 02 — Think9 Brain

## 1. What it is

**Think9 Brain is a decision memory for a multi-brand operator.**

It continuously reads the artifacts Think9 already produces — meeting notes, Slack threads,
transcripts, legal playbooks — and constructs from them a structured, permission-aware,
time-aware record of *what the organization decided, why, on what evidence, and what
happened next.* Employees query that memory in natural language and receive a reconstructed
decision with citations, not a list of documents.

It is deliberately **not**:

| Not this | Because |
|---|---|
| A chatbot over uploaded documents | That answers "what does the document say." The question is "what did we decide, and is it still true." |
| An enterprise search product | Think9 should **buy** search. See the build-vs-buy verdict in §8. |
| An autonomous decision-maker | It reconstructs and recommends. Humans decide and ratify. Always. |
| A total-capture knowledge base | Snowden (2002) is right that tacit knowledge cannot be fully externalized. We capture decisions, and route to people for the rest. |

### The one-sentence version

> Enterprise search tells you where the document is. Think9 Brain tells you what the
> organization decided, why, what it rejected, whether that is still authoritative, and what
> a different brand learned when it tried the same thing.

---

## 2. Who uses it

| Persona | Primary question | What Brain gives them |
|---|---|---|
| **New joiner** (e.g. an ABM three weeks in) | *"Have we dealt with this before?"* | Precedent without needing to know who to ask. Removes the senior-calendar bottleneck. |
| **Brand lead** | *"What did the other brands learn?"* | Cross-brand patterns with the conditions under which they held. |
| **Function lead** (sourcing, legal, growth) | *"What is our current standard, and who is off it?"* | Authoritative policy plus decisions that rest on superseded versions. |
| **Approver** | *"Why am I being asked this, and what's the precedent?"* | Context arrives *with* the request instead of being reconstructed in the meeting. |
| **Leadership** | *"Where are we repeating ourselves?"* | Repeated-decision and repeated-question rates as portfolio signals. |
| **Domain owner** | *"Is our memory accurate?"* | The ratification queue — the control that keeps memory trustworthy. |

---

## 3. The core experience

A query returns a **Decision Card**, not prose. Using the prototype's seeded data:

```
┌──────────────────────────────────────────────────────────────────────────┐
│  Why did Vanya stop using Meridian Botanicals?                           │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  DECISION                                          [ACTIVE] [HIGH CONF.] │
│  Discontinue Meridian Botanicals as primary extract supplier;            │
│  contract Kaveri Naturals effective 1 October 2025.                      │
│                                                                          │
│  WHY                                                                     │
│  Delivered lead time drifted from a quoted 21 days to 45 days over       │
│  three quarters, against a recorded assumption that it would hold near   │
│  21. Two realised failures in one quarter — a 12-day stockout on hair    │
│  oil 200ml (~1,400 units estimated lost sell-through) and a two-month    │
│  deferral of the bhringraj serum launch — exceeded the value of the      │
│  ~12% unit-cost saving that drove the original choice.        [doc_002]  │
│                                                                          │
│  ALTERNATIVES CONSIDERED                                                 │
│  ✗ Stay with Meridian + safety stock — ties up working capital, does     │
│    not address reliability or single-facility exposure         [doc_002] │
│  ✗ Dual-source — duplicated QA overhead at current volume;              │
│    revisit above 40,000 units/month                            [doc_002] │
│  ✗ Trident Extracts — 500kg MOQ still unattractive on working capital    │
│                                                                          │
│  ASSUMPTION THAT FAILED                                                  │
│  ⚠ "Meridian holds lead time at or near 21 days"                        │
│    Recorded 2024-11-08 · Invalidated 2025-09-12 by this decision         │
│                                                                          │
│  SUPERSEDES                                                              │
│  ← dec_001 Contract Meridian Botanicals (valid 2024-11-15 → 2025-09-30)  │
│                                                                          │
│  OUTCOME                                                                 │
│  Delivered lead time averaged 26 days across Q3 FY26–Q1 FY27. No         │
│  extract-attributable stockouts since changeover.                        │
│                                                                          │
│  PEOPLE   Priya Raghavan (approver) · Meera Joshi · Arjun Mehta          │
│  EVIDENCE 2 documents · 4 cited passages          [view sources]         │
│                                                                          │
│  ─────────────────────────────────────────────────────────────────────  │
│  RELATED — another brand applied this                                    │
│  → dec_007 Solstice contracted Kaveri (Feb 2026), citing this decision   │
│    as precedent. Noted 3 material context differences.                   │
└──────────────────────────────────────────────────────────────────────────┘
```

Note what is present that a document-search result cannot produce: **the rejected
alternatives and why**, **the assumption that failed**, **the supersession link**, **the
outcome**, and **the downstream reuse**.

---

## 4. What the system knows — and what it must not

### It should know
- Ratified decisions, their rationale, alternatives, assumptions, evidence, and outcomes
- Policies and legal standards, with validity periods and supersession
- Experiments and their results, including the ones that failed
- Which decisions are currently authoritative, and which have been replaced
- Generalized cross-brand learnings, with the conditions under which they held
- Who was involved — the transactive-memory directory layer

### It must not know, or must not surface
- Anything the requesting employee cannot access in the source system (§6)
- Individual performance, compensation, or disciplinary matters
- Personal data beyond what is necessary — with a deletion path that reaches chunks and
  vectors, because DPDP erasure rights are ruinous to retrofit
- Brand-confidential specifics crossing a brand boundary — only ratified, de-identified
  patterns cross (see `diagrams/cross-brand-learning.mmd`)

### A deliberate omission
Think9 Brain does **not** attempt to capture "all organizational knowledge." That framing is
what produced a generation of unused wikis. It captures **decisions**, because decisions are
the unit that (a) has a clear owner, (b) has a natural ratification moment, and (c) is what
people actually search for when they say "have we done this before."

---

## 5. What it does autonomously vs. what needs a human

| Autonomous (read-only, reversible) | Requires a named human |
|---|---|
| Search, retrieve, rank | **Ratify a decision record** (provisional → active) |
| Summarize | **Change authoritative memory** (supersede / retire / dispute) |
| Reconstruct decision context | **Publish a cross-brand learning** |
| Compare across brands | **Any legal or regulatory conclusion** |
| **Detect** candidate contradictions | **Adjudicate** a contradiction |
| Identify precedent | High-impact / one-way-door recommendations |
| Draft a recommendation | |
| **Propose** a decision record | |

The pattern is consistent: **the AI proposes, a named human disposes.** Note especially the
contradiction row — the system *flags*; it does not *decide*. When the prototype detects that
the Solstice SPF claim rests on a superseded legal standard, the correct behaviour is to
route it to Legal with the evidence, not to declare the claim non-compliant.

**Abstention is a first-class outcome.** *"I don't have enough evidence to answer this; here
is who would know"* is a correct and valuable response. In a system whose entire value
proposition is trustworthiness, a confident fabrication is far worse than a useful refusal.

---

## 6. Four properties that make this more than RAG

### 6.1 Decisions are typed objects, not chunks
The primary unit of memory is a `DecisionRecord` with an explicit schema (see
`diagrams/decision-memory.mmd`). Documents are *evidence for* decisions, not the thing being
remembered. The highest-value field in the entire schema is `alternatives[].why_rejected` —
because it is the one thing no amount of search can recover, and per Szulanski it is
precisely the causal ambiguity that blocks transfer between brands.

### 6.2 Memory is bitemporal
Every record carries **valid time** (when it governed the business) and **transaction time**
(when Think9 believed it). This makes three genuinely different questions answerable:

| Question | Parameters | Answer from seeded data |
|---|---|---|
| Who is our supplier? | `as_of_valid = now` | Kaveri Naturals |
| Who was our supplier in March 2025? | `as_of_valid = 2025-03-01` | Meridian — *superseded Sept 2025, here's why* |
| What did we **believe** in March 2025? | both = `2025-03-01` | Meridian, believed reliable — the failure wasn't known yet |

PostgreSQL 18 enforces valid-time non-overlap natively via `WITHOUT OVERLAPS`, so "no two
authoritative decisions for the same scope overlap in time" is a database constraint rather
than application logic. Postgres provides **nothing** for transaction time — that axis is
ours to build, and we say so rather than pretending otherwise.

### 6.3 Cross-brand learning transfers patterns, not records
Brand A's confidential decision never reaches Brand B. A ratified, de-identified
**Generalized Learning** does — accompanied by a **context-difference panel** stating how the
originating situation differed. This is the anti-cargo-cult control: a system that says
*"Brand A did X, so do X"* is actively harmful. The seeded learning `gl_001` carries
`evidence_strength: low` and the note `n=1, no counterfactual — a prior to test, not a rule
to apply`, plus an explicit record of **what did not transfer**.

### 6.4 Permissions live in the query predicate, never the prompt
Content the requester cannot see never enters the model's context window. Every retrieval is
pre-filtered by an ACL join at the database layer. A permission bug is therefore a failing
test, not a prompt-engineering hope — and the prototype ships that test.

---

## 7. What Think9 Brain does *not* solve

Stated plainly, because a proposal with no acknowledged limits reads as junior.

- **It cannot make a decision that was never discussed anywhere retrievable.** If the
  reasoning existed only in a phone call, Brain has nothing to reconstruct.
- **It cannot fix bad permission hygiene — it exposes it.** This is the Copilot lesson:
  retrieval removes the security-through-obscurity that was previously load-bearing. A
  permission-hygiene audit must precede go-live.
- **It cannot substitute for judgment.** It supplies context and precedent. The decision
  remains a human act, and the design actively resists automation bias.
- **It cannot capture tacit knowledge in full.** Hence the directory layer.
- **It cannot guarantee immunity from prompt injection.** CaMeL demonstrates provable
  resistance at a measured cost of ~7 points of task success. We limit blast radius; we do
  not claim immunity.

---

## 8. Build vs. buy — the honest answer

**If Think9's problem were "we can't find things," the right answer is to buy Glean and
stop.** We mean that literally. Glean and M365 Copilot deliver the hardest unglamorous 70%
of any system like this: connector maintenance across 30 brands' tool estates, per-document
ACL ingestion and identity sync, incremental crawling, hybrid retrieval quality, and
citation-grounded answering. M365 Copilot additionally brings a permission model — *"data
access is always scoped to the signed-in user's permissions"* — plus Conditional Access,
Purview labelling, and in-app distribution that no internal build can match.

**And decisions-as-objects is not an unmet gap either.** Cloverpop's **Decision Bank**
captures *"what was decided, why, by whom, and what happened."* Aera's **Decision Data
Model** captures decisions "along with their context, actions taken, and outcomes." ADRs have
done a simpler version since 2011, supersession included. Claiming novelty here would be
false, and a technical reviewer may well know these products.

**The actual gap is the conjunction.** No product we could identify combines all four:

| Property | Glean / Copilot | Cloverpop / Aera | ADRs | **Think9 Brain** |
|---|---|---|---|---|
| Decisions **derived from artifacts people already produce** | ✗ (documents) | ✗ (workflow-first — you must run their process) | ✗ (hand-authored) | **✓** |
| **Bitemporal validity + supersession** | ✗ (recency only) | ✗ (not documented) | ✓ (status only) | **✓** |
| Retrieval under **existing enterprise permissions** | ✓ | ✗ | ✗ | **✓** |
| **Cross-brand generalization** | ✗ (structurally prevented by per-user scoping) | ✗ | ✗ | **✓** |

The workflow-first distinction is the decisive one for Think9. Cloverpop works because
someone ran a Cloverpop workflow. **Think9's decisions already happened, informally, in Slack
threads and meetings — and nobody will retroactively fill in a form.** Derivation from
existing artifacts is not a convenience feature; it is the only mechanism that reaches the
decisions that actually matter.

Note we say *"no product we could identify"* — not *"no product exists."* A stealth or
recently-launched product would not have surfaced in our research.

**Therefore:**
- **BUY / ADOPT** the retrieval substrate — Glean if budget allows, Onyx (MIT) self-hosted
  otherwise. Adopt Unstructured (Apache-2.0) for parsing. Do not build connectors or ACL sync.
- **BUILD** only three things — roughly 25% of the system and 100% of the defensibility:
  1. The extraction-and-ratification pipeline that turns existing artifacts into decision
     objects
  2. The bitemporal supersession layer with outcome write-back
  3. The cross-brand transfer boundary

**And run the cheap test first.** Before building a platform, put a decision schema in a
Notion database and see whether anyone maintains it for a month. If nobody ratifies records
when it costs them thirty seconds, no amount of architecture will save the project — and
Think9 will have learned that for the price of an afternoon. This is recommended as Day 1 of
the roadmap.

---

**Next:** [`03-system-architecture.md`](03-system-architecture.md) — the architecture, the
deterministic/LLM boundary, and what we deliberately did not build.
