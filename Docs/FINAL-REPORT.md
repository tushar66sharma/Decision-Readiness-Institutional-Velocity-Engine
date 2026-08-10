# THINK9 AI & INTELLIGENCE CHALLENGE
## TRACK 3 — DECISION VELOCITY & INSTITUTIONAL MEMORY
### Think9 Brain

---

## 1. Executive summary

Think9 is building 30+ consumer brands simultaneously. Every brand generates a continuous
stream of operational decisions — supplier selection, claim approval, pricing, launch
sequencing — made in meetings and Slack threads. The decision survives as an artifact. The
*reasoning* does not.

The conventional diagnosis is "we can't find things," and the conventional fix is
enterprise search. **If that were the problem, the right answer would be to buy Glean and
stop.** We say that plainly, and we mean it.

But watch what actually happens when someone asks *"can we launch with this claim?"*
Search returns ten documents in two seconds. The employee then spends two hours doing the
real work: sequencing those documents in time, working out which are still authoritative,
inferring reasoning nobody wrote down, and finding the person who remembers the rest.

> **The bottleneck is not access to information. It is reconstructing the context required
> to make a decision.**

That reconstruction cannot be made faster by better ranking, because the structure it
needs does not exist in the source material. **A decision is not a document.** It is a
temporal object: a problem, a choice, a rationale, alternatives that were rejected *and
why*, assumptions it rested on, evidence, an accountable owner, a validity period, and an
outcome that only becomes knowable months later.

**Think9 Brain** constructs that object from artifacts Think9 already produces, has a
named human ratify it, tracks it bitemporally so the system knows what was true *then*
versus what is authoritative *now*, enforces permissions in the query predicate, and
transfers learnings between brands as generalized patterns rather than copied conclusions.

A working prototype accompanies this proposal: **146 passing tests, 20/20 evaluation
cases, zero permission leaks with a negative control proving the test is not vacuous.**

---

## 2. The problem

At 30 brands, coordination cost does not scale linearly. Brooks' formula `n(n−1)/2` gives
**435 pairwise brand-to-brand coordination paths** *(our arithmetic, not a cited finding)*.
A shared centre running 30 brands faces something closer to the square of a single brand's
coordination load. Every one of those paths is a channel along which a learning could
travel, and usually doesn't.

The industry evidence is sobering and we put it up front rather than in an appendix:

- **Thrasio** raised over $3B, was valued at $10B in 2021, and filed **Chapter 11 in
  February 2024**. The aggregator thesis was that a shared centre produces synergies; at
  scale they inverted into overhead.
- **Mensa Brands'** FY24 filings show the signature pathology: **employee costs +35% YoY
  while advertising spend fell 38%** — coordination cost growing faster than the activity
  it supports.
- **P&G**, the best multi-brand operator in the world, shed ~100 brands to keep the 70–80
  producing ~90% of sales.

Think9 proposes to run 30+ brands *simultaneously, from the ground up*. This proposal does
not assume that is easy. It argues it is survivable only with something none of those
companies had: **a decision layer that makes each brand's learning available to the other
twenty-nine without adding a coordination path.**

### Why knowledge doesn't move between brands — and it isn't unwillingness

The most important research finding for a multi-brand portfolio is counter-intuitive.
**Szulanski (1996)** studied **271 best-practice transfers across 8 companies**. The
barrier is not motivation. The dominant impediments were the recipient's **absorptive
capacity**, **causal ambiguity** — *nobody can articulate why it worked* — and an
**arduous relationship** between source and recipient.

A system that only improves *distribution* addresses none of the three. **Capturing
rationale attacks causal ambiguity directly**, which is why `rationale` and
`why_rejected` are the highest-value fields in our schema.

Two findings complete the picture. **Walsh & Ungson (1991)** established that
organizational memory is distributed across several retention facilities — individuals,
culture, **transformations** (the decision logic itself), structures, archives. A document
repository captures *one*. The decision logic lives in the transformations bin, which is
exactly what turnover empties with no residue. And **Argote, Beckman & Epple (1990)** found
knowledge acquired through doing *"depreciates rapidly"* — institutional memory is not a
stock that accumulates automatically.

### A note on evidence

The claim that knowledge workers spend "2.5 hours a day searching for information" appears
in most decks on this topic. We traced it: IDC's 2001 paper cited a 1998 presentation that
does not contain the claim, and IDC's own later studies found ~8.8 hours *per week*. **We
do not use it.** The same applies to "Bain found a 95% correlation" (Bain said 95%
*confidence level*) and five other common statistics, all documented in
[`research/sources.md §0`](research/sources.md).

This cost us the punchy headline numbers. What replaced them is an ROI *model* Think9
populates from its own baseline. That is less rhetorically satisfying and considerably
more defensible — and a decision-intelligence system that launches with fabricated metrics
has failed its own thesis on day one.

---

## 3. Opportunity

Speed and rigour are **complements, not a trade-off** — the standard objection to any
decision-velocity system, and the evidence refutes it:

- **McKinsey (n=1,259):** respondents reporting *fast* decision-making were **1.98× more
  likely** to also report *high-quality* decisions.
- **Eisenhardt (1989):** fast decision-makers used **more** information and generated
  **more** alternatives. What distinguished them was *real-time* information availability.
- **Bain (~800 companies):** top-quintile decision performers show TSR roughly **6
  percentage points** higher.

Slowness does not buy rigour. It buys latency.

**One boundary condition, stated rather than hidden:** Judge & Miller (1991) found decision
speed improves performance **only in high-velocity environments**. India's D2C consumer
market qualifies.

---

## 4. What Think9 Brain is

A decision memory for a multi-brand operator. It reads meeting notes, Slack threads,
transcripts and legal playbooks; constructs structured decision records; and answers
operational questions with reconstructed decisions rather than document lists.

The output is a **Decision Card**, not prose — see `12-product-experience.md`. Using real
prototype data, *"Why did Vanya stop using Meridian Botanicals?"* returns the decision, the
rationale, **three rejected alternatives with reasons**, **the assumption that failed**
("lead time holds near 21 days"), the supersession link, the recorded outcome, and the
downstream reuse by another brand.

None of that is retrievable by ranking documents.

### What it does not do

- It cannot reconstruct a decision that was never discussed anywhere retrievable.
- **It cannot fix bad permission hygiene — it exposes it.** Microsoft's own M365 Copilot
  deployment blueprint has *"Remediate oversharing"* as its **first pillar**. The mechanism
  matters more than any statistic: Copilot does not bypass permissions, it respects them
  exactly — and retrieval removes the security-through-obscurity that was previously
  load-bearing. A permission-hygiene audit must precede go-live.
- It cannot substitute for judgment.
- It cannot guarantee immunity from prompt injection (§9).

---

## 5. Architecture

Full detail in [`03-system-architecture.md`](03-system-architecture.md); ten rendered
diagrams in [`diagrams/`](diagrams/).

```text
Sources → Connectors (ACL extraction, fail closed) → Ingestion (ACL projected onto
EVERY chunk) → Decision Extraction → HUMAN RATIFICATION → Knowledge Store (PG18)
→ 8-node Query Orchestrator → Evidence → Decision Card
```

Shipped as a **modular monolith**. Four services on day one would mean four deploy
pipelines, four on-call surfaces, and a distributed transaction across the ratification
write path — for a system with no proven users. The seams are identified and each has a
stated trigger.

### The deterministic / LLM boundary

Getting this wrong is the most common failure in AI architecture proposals.

| Deterministic code | LLM |
|---|---|
| Permission filtering | Query understanding |
| Temporal validity resolution | Decision extraction |
| Supersession traversal | Contradiction **assessment** |
| Rank fusion (RRF) | Answer synthesis |
| Contradiction **candidate detection** | Cross-brand generalization |
| Citation linkage, audit logging | |

Note the contradiction split: deterministic SQL finds candidate pairs; the LLM only judges
whether a pair genuinely conflicts. The expensive, nondeterministic step runs on a handful
of candidates rather than the corpus.

### Why plain vector RAG is insufficient — evidence, not assertion

**BEIR (NeurIPS 2021)**, 18 datasets, strict zero-shot: **DPR scores −47.7% relative to
BM25.** Only **BM25 + cross-encoder reranking** reaches **+11%**. Its companion finding is
decisive here — *in-domain performance does not predict out-of-domain generalization* — and
30 brands means 30 vocabularies of SKUs, campaign codenames and supplier names no public
embedding model ever trained on.

Microsoft's own published table shows the failure's shape: on **keyword queries, vector
search scores 11.7 against keyword's 79.2**. Dense retrieval doesn't degrade gracefully on
identifiers; it fails confidently. Read honestly, that table also shows hybrid alone barely
beats vector alone — the large gains come from reranking. **Hybrid buys robustness on the
tail; reranking buys precision on the head.**

We also mitigate the **filtered-ANN trap**, which is fatal for a system where every query
is permission-filtered. pgvector's docs: *"If a condition matches 10% of rows, with HNSW
and default `hnsw.ef_search` of 40, only 4 rows will match on average."* Mitigations:
`iterative_scan = relaxed_order`, `ef_search = 100`, B-tree indexes on every filter column,
and per-brand index partitioning.

---

## 6. Decision memory and temporal reasoning

**This is the differentiator.**

Every record carries **valid time** (when it governed the business) and **transaction
time** (when Think9 believed it). Three genuinely different questions become answerable —
verified in the prototype's test suite:

| Question | Parameters | Answer |
|---|---|---|
| Who is our supplier? | `as_of_valid = now` | Kaveri Naturals |
| Who was our supplier in March 2025? | `as_of_valid = 2025-03-01` | **Meridian** — superseded Sept 2025, here's why |
| What did we **believe** in March 2025? | both = `2025-03-01` | Meridian, believed reliable — *the lead-time failure was not yet known* |

**PostgreSQL 18** is the target specifically because it added native `WITHOUT OVERLAPS`
temporal constraints, making "no two authoritative decisions for the same scope overlap in
valid time" a **database guarantee** rather than application logic.

Equally, **Postgres provides nothing for transaction time** — the PG19 docs state system
time *"can be emulated using triggers or external extensions."* Any proposal claiming
Postgres does bitemporal out of the box is wrong. That axis is ours to build, and we say so.

Lineage uses **W3C PROV-O**: `prov:wasRevisionOf` already means "this is a revision of
that." We don't invent vocabulary. And `supersedes` ≠ `amends` — a single boolean flag is
insufficient, a distinction the ADR community learned the hard way.

**Why authority is resolved before the model sees anything:** the EMNLP 2024
knowledge-conflicts survey establishes that LLMs handle inter-context conflict unreliably.
Passing a superseded record and its replacement together and hoping the model picks
correctly is exactly the failure mode that research documents. We resolve deterministically
and pass one record plus a flag.

---

## 7. Cross-brand learning

The transfer boundary is where this either creates value or does damage.

```text
Brand A decision (confidential) → outcome recorded
   → Generalization Agent: strip identifiers, reduce to pattern + CONDITIONS,
     record what did NOT transfer, grade evidence strength
   → HUMAN RATIFICATION (mandatory)
   → portfolio tier
   → Brand B retrieves pattern + CONTEXT-DIFFERENCE PANEL
```

The context-difference panel is the anti-cargo-cult control. In the prototype, when a
six-day-old joiner on Brewhaus asks about multi-SKU launches, the system returns the
pattern, the conditions under which it held, **what did not transfer** (the
sequencing-compounds assumption *failed*), and `evidence_strength: low — n=1, one brand,
one category, no counterfactual. A prior to test, not a rule to apply.`

A system that says *"Brand A did X, so do X"* is actively harmful. Shipping the reasoning
rather than the conclusion is precisely what attacks Szulanski's causal-ambiguity barrier.

---

## 8. Human-in-the-loop

**The AI proposes; a named human disposes.** Autonomous: search, summarize, reconstruct,
compare, *detect* contradictions, draft recommendations, *propose* records. Requires a
named human: ratifying a record, changing authoritative memory, publishing a cross-brand
learning, any legal conclusion, *adjudicating* a contradiction.

Four design rules, drawn from why KM systems historically fail:

1. **Ratification costs seconds, not minutes.** One-click accept from Slack. If it takes
   five minutes nobody does it, memory goes stale, and the system becomes a document
   graveyard.
2. **Route to a person, never a queue.** Unowned queues are where records die.
3. **Silence is not consent.** The seeded corpus contains the counter-example verbatim —
   *"no response received from Legal; proceeded to print."* We must not automate that.
4. **Rejection is productive** — a rejected record keeps its reason.

**Abstention is a first-class outcome.** *"I don't have enough evidence; here is who would
know"* is correct and valuable. In a system whose entire value is trustworthiness, a
confident fabrication is far worse than a useful refusal.

---

## 9. Security

Permission propagation runs source → connector (fail closed) → **ACL projected onto every
chunk** → index with version stamp → **predicate pushed inside the SQL** → re-check at
assembly → audit.

Three details carry most of the weight:

- **Chunking silently drops ACLs.** Microsoft documents this explicitly: if a skillset
  chunks documents, ACL fields must move to index projections. Embeddings inherit no
  permissions. This is where most home-grown RAG leaks.
- **Pre-filter, never post-filter.** Post-trimming leaks via result counts and destroys
  recall. Azure's own docs warn a security filter is *"just a string used in a filter
  expression"* — a convention, not a boundary.
- **Re-check at assembly** answers Zanzibar's *new enemy* problem: an employee moves brands,
  loses channel access, and a naive index still serves content posted afterwards.

### Prompt injection — the honest position

Think9 Brain has two legs of Willison's **lethal trifecta** by construction: private data
access and untrusted-content exposure. **So the posture reduces to controlling the third —
egress.**

The **Slack AI case (PromptArmor, 2024)** is directly on point because we ingest Slack: an
attacker posts injection text in a public channel they alone inhabit; it lands in the same
context as the victim's private data. **Slack rejected the report, calling the retrieval
scope "intended behavior."** The risk cannot be outsourced to the platform.

Controls that work: no tool access or network egress from the synthesis node; **no
auto-rendered markdown images or external links** (the prototype enforces `img-src 'none'`
via CSP and never uses `innerHTML`); LLM Map-Reduce sandboxing per document;
Plan-Then-Execute.

What does not work, said openly: injection classifiers as a primary control. Willison:
*"95% is very much a failing grade."* Anthropic's own data: ~0.1% attack success
single-attempt rising to **5–6% after 100 adaptive attempts**, with the explicit conclusion
that model-layer protection *"can't stand alone."* CaMeL demonstrates provable resistance
at a measured cost of **~7 points of task success (77% vs 84% on AgentDojo)**.

**We limit blast radius. We do not claim immunity.**

**India DPDP:** relevant obligations are designed for — reasonable security safeguards,
breach notification, and erasure propagating to chunks *and* vectors (ruinous to
retrofit). **Every primary Government of India URL returned HTTP 403 to automated
verification**, so section numbers and penalties come from secondary sources and must be
confirmed by counsel. Nothing here is legal advice.

---

## 10. Prototype

Runs offline, deterministically, with no API key. All data synthetic.

```
146 tests passed in 4.14s     (119 + 27 Postgres-backed; the 27 skip without a database)

Evaluation:  20/20 cases (100%)   p50 ~1.5-4ms   p95 <10ms
  abstention 2/2 · contradiction 2/2 · cross-brand 3/3 · reconstruction 4/4
  outcome 1/1 · permission 3/3 · permission-control 1/1 · temporal 4/4

HARD GATES
  permission leakage    0   (build-failing)
  hard-gate failures    0
  VERDICT: PASS
```

Latency is the in-memory store in deterministic mode — **not** a production prediction, since
production is dominated by LLM round-trips measured in seconds. It is quoted as a range
because it is not stable: repeated runs on the same laptop varied roughly 3× on p50 and 4×
on p95. Reported because it is what was measured, and reported as a range because a single
figure would imply a precision that does not exist. Case results and the hard gates, by
contrast, are deterministic and reproduce exactly.

### The PostgreSQL 18 path — executed and verified

Run against **PostgreSQL 18.4 + pgvector 0.8.6**. The central claim is demonstrated rather
than asserted:

```
ERROR: conflicting key value violates exclusion constraint "decision_no_valid_overlap"
```

Ten constraint tests pass — overlapping validity rejected, adjacent ranges accepted,
semantic UPDATE and DELETE blocked by the immutability triggers, empty ACLs rejected,
audit log undeletable. End-to-end in real SQL: hybrid retrieval fused by RRF, the
permission predicate running **inside** the query (`doc_009` invisible to a brand persona,
visible to leadership — the negative control), bitemporal as-of returning `dec_001` for
March 2025 and `dec_002` today, recursive supersession chains, and the SPF stale-basis
contradiction detected in pure SQL: `dec_005 rests on dec_003, superseded by dec_004`.

**Twelve real bugs**, recorded because a prototype where nothing went wrong usually means
nothing was checked. The grouping matters more than the count — each verification layer
caught a class the previous layer was structurally unable to see. Three came from the test
suite:

1. **Abstention was unreachable.** The stoplist omitted interrogatives, so *"What is our
   policy on X?"* matched on the token *"what"* — the system could always find "evidence"
   and would never abstain.
2. **Cross-brand intent silently misclassified.** The pattern required the literal phrase
   "another brand", so *"Has another **Think9** brand run this?"* fell through to `general`.
   It passed initially only because learnings were attached unconditionally — masking it.
3. **Permission is not relevance.** Every readable learning was attached to every answer,
   putting a launch-strategy pattern inside a legal-validity response.

Three appeared only once the real database ran — which is precisely the argument for
running it:

4. **PG18 changed the Docker data-directory convention** (`/var/lib/postgresql`, not
   `/var/lib/postgresql/data`). The container exits immediately otherwise. This would
   have shipped as broken config.
5. **A trigger that worked by accident** — `reject_delete()` referenced a column
   `audit_log` doesn't have, so deletes were blocked by a runtime error rather than the
   intended guard. Right outcome, wrong mechanism, fragile.
6. **The two backends had diverged.** A citation was hardcoded in Python rather than
   stored as data, so Postgres never received the lineage edge and silently failed to
   detect the SPF contradiction. That bug also exposed a bad test of ours — the
   stale-basis check asserted `len(stale) >= 0`, which can never fail.

And six surfaced **only when a human clicked through the interface**, while the API suite
reported green throughout:

7. **Presence in the result set was treated as relevance.** Decisions were anchored to
   every retrieved document, and hybrid retrieval always returns *something*.
8. **The contradiction alert fired on the wrong subject** — on the cited policy rather than
   the decision resting on it, so one legal contradiction appeared on nearly every query.
   **An alert that fires everywhere trains users to ignore it, which is worse than having
   none.**
9. **A hard domain filter hid the exact cross-domain dependency the system exists to
   surface** — a *marketing* decision resting on a *legal* policy was filtered out of a
   query inferred as `legal`.
10. **Abstention shipped a payload** — "I don't have enough evidence" arrived alongside
    decision records.
11. **A demo control silently reassigned the user's identity**, making a correctly-working
    permission model look broken.
12. **Results never showed who asked**, so two permission-scoped answers were visually
    indistinguishable.

**Bugs 7–12 are the most instructive finding in the whole exercise.** Every one was live
while 117 tests and 20/20 evaluation cases reported PASS. The backend was correct; the
interface was telling a false story. Automated tests only catch what someone thought to
assert — and for a system whose entire value proposition is trustworthiness, **a correct
answer presented misleadingly is not a smaller failure than a wrong answer.** This is why
`08-30-day-roadmap.md` allocates Days 22–26 to the interface rather than treating it as
polish, and why adoption — not retrieval quality — is named the dominant risk in
`11-risks-and-guardrails.md`.

### What the prototype does NOT demonstrate

Stated plainly, because the value of the verification above depends on being precise about
its boundary:

- **No LLM call occurs in the agent pipeline.** `llm.complete()` is never invoked. The
  provider abstraction is implemented and correct, but query understanding runs on regex
  rules and decision cards are rendered deterministically from structured fields. That is
  the right call for the *card* — `rationale` and `why_rejected` are already structured, so
  paraphrasing them through a model would add hallucination surface and remove
  reproducibility — but it means **the LLM-dependent nodes are specified, not proven.**
- **Decision extraction is not built.** The prototype ships pre-ratified decision records as
  fixtures. Mining candidate decisions out of raw meeting notes is the write path in
  `diagrams/data-ingestion.mmd`, and **its precision is the variable that determines whether
  the entire system is trustworthy** — which is why the roadmap gates on it at Day 16 rather
  than assuming it.
So what is proven is the **deterministic core** — permission enforcement, bitemporal
resolution, supersession lineage, hybrid retrieval, contradiction detection, abstention —
against both an in-memory store and real PostgreSQL 18. What is *not* proven is extraction
quality on messy real text, which no synthetic corpus could establish anyway.

### `PostgresStore` — wired, and what wiring it exposed

An earlier draft listed "PostgresStore is not wired into the API" as a known gap. It is now
implemented against the full `Store` protocol, selected by `STORE_BACKEND=postgres`, and
covered by 27 tests that skip cleanly when no database is present.

Building it was worth more than the feature. Writing a second implementation forced the
`Store` protocol to stop understating itself — it declared three methods while the agent
graph called nine and the API reached into two backend-specific attributes on top of that.
An interface that understates its surface is not a seam; the second implementation
discovers the real contract by crashing.

Then `scripts/verify_parity.py` ran the same questions through both backends as the same
people, and they disagreed — which surfaced the worst defect found in this prototype.
`hybrid_search()` built its lexical query with `websearch_to_tsquery`, which **ANDs** its
terms: *"Why did we stop using Meridian Botanicals?"* became
`'stop' & 'use' & 'meridian' & 'botan'` and matched **0 of 36 chunks**. The lexical
retriever contributed nothing, so the production path was silently **dense-only** — the
precise failure this document argues against in §5, shipped inside the function written to
prevent it.

`verify_pg.py` had passed the whole time. It asserted that `doc_002` appeared in the top 3,
which dense retrieval alone satisfies. **A check that the surviving half of a system can
pass alone cannot detect that the other half is dead.**

Fixed via `text_to_or_tsquery()`, which routes through `to_tsvector` first — inheriting
stemming and the stopword list rather than ORing raw words — and leaves `ts_rank_cd` to
rank. Matches went 0 → 18 of 36, and a regression test now asserts the lexical half matches
something.

The parity harness deliberately does **not** assert identical ranking. The two lexical
rankers are different algorithms: BM25 in memory, cover-density in Postgres, as
`06-tech-stack.md` §3 already states. It asserts what is true and matters — reference data,
lineage, temporal records, rendered dates, intent, abstention, confidence and the permission
boundary are identical, and **Postgres never loses a result the in-memory store finds.** It
returned a strict superset in every case.

---

## 11. Evaluation

Two **hard gates**: permission leakage = 0 (with a negative control proving the exclusion
tests aren't vacuous), and extraction precision ≥ ~70% before widening the corpus.

Gate releases on **faithfulness** (0.95 human agreement). Treat **context relevance** as
diagnostic only — 0.70 agreement, and the RAGAS authors themselves called it *"the hardest
quality dimension to evaluate."* Use **LongMemEval** as the external reference: peer-reviewed,
non-vendor-authored, and two of its five categories are temporal reasoning and knowledge
updates.

**Do not select components on vendor benchmarks.** The same memory system scored **84%,
58–66%, and 75%** across three publications depending on who measured — a spread exceeding
any claimed inter-system difference.

---

## 12. Business impact

**No invented numbers appear anywhere in this proposal.** `10-business-impact.md` supplies
formulas with named variables and a baseline measurement protocol — including a
stepped-wedge cluster-randomized rollout and a pre-committed falsification threshold.

```text
Annual context-reconstruction hours saved = D × R × Δ
  D = decisions/year requiring precedent research   (measure)
  R = mean research hours per decision              (measure)
  Δ = proportional reduction                        (MEASURE, never assume)
```

Bain's four dimensions — **quality, speed, yield, effort** — are the KPI schema; *effort* is
the most under-instrumented and the easiest to demonstrably reduce.

---

## 13. 30-day roadmap

| Days | Focus | Gate |
|---|---|---|
| 1–3 | Problem validation, architecture, **permission-hygiene audit** | Audit complete **before** any ingestion |
| 4–7 | Data model, decision schema, initial ingestion | Schema review |
| 8–14 | Hybrid retrieval, decision memory | Recall@10 baseline |
| 15–21 | Agent orchestration, temporal reasoning, contradiction detection, approval | **Day 16: extraction precision ≥70%** or freeze corpus |
| 22–26 | Frontend, decision cards, citations, confidence | Usable by a non-author |
| 27–30 | Evaluation, security, observability, deployment, demo | Permission leakage = 0 |

**Day 1 recommendation: run the cheap test first.** Put a decision schema in a Notion
database and see whether anyone maintains it for a month. If nobody ratifies records when
it costs thirty seconds, no amount of architecture saves the project — and Think9 learns
that for the price of an afternoon.

30 days produces a **measurable MVP on a narrow corpus**, not a production system for 30
brands. `08-30-day-roadmap.md` contrasts Day-30 delivery against production requirements
across nine dimensions.

---

## 14. Build vs buy — the honest answer

**If Think9's problem were "we can't find things," buy Glean and stop.** Glean and M365
Copilot deliver the unglamorous 70%: connector maintenance across 30 brands' tool estates,
ACL ingestion and identity sync, incremental crawling, retrieval quality. M365 Copilot adds
a permission model — *"data access is always scoped to the signed-in user's permissions"* —
plus Purview labelling and in-app distribution no internal build can match.

**And decisions-as-objects is not an unmet gap either.** **Cloverpop's Decision Bank**
captures *"what was decided, why, by whom, and what happened."* **Aera's Decision Data
Model** captures decisions "along with their context, actions taken, and outcomes." ADRs
have done a simpler version since 2011. Claiming novelty here would be false, and a
technical reviewer may well know these products.

**The gap is the conjunction.** No product we could identify combines all four:

| | Glean / Copilot | Cloverpop / Aera | ADRs | **Think9 Brain** |
|---|---|---|---|---|
| Derived from artifacts people already produce | ✗ documents | ✗ workflow-first | ✗ hand-authored | **✓** |
| Bitemporal validity + supersession | ✗ recency only | ✗ | ✓ status only | **✓** |
| Existing enterprise permissions | ✓ | ✗ | ✗ | **✓** |
| Cross-brand generalization | ✗ structurally prevented | ✗ | ✗ | **✓** |

The workflow-first distinction is decisive. Cloverpop works because someone ran a Cloverpop
workflow. **Think9's decisions already happened, informally, in Slack — and nobody will
retroactively fill in a form.**

We say *"no product we could identify,"* not *"no product exists."*

**Therefore: BUY/ADOPT** the retrieval substrate (Glean, or Onyx MIT self-hosted),
Unstructured (Apache-2.0) for parsing. **BUILD** three things — the extraction-and-ratification
pipeline, the bitemporal supersession layer, and the cross-brand transfer boundary. Roughly
25% of the system and 100% of the defensibility.

---

## 15. Risks — and how this fails

Full register in [`11-risks-and-guardrails.md`](11-risks-and-guardrails.md). The three
realistic failure modes, stated without hedging:

1. **Extraction precision too low to trust.** Below ~70% users disengage and it becomes a
   document graveyard. *Detection:* golden-set precision, ratifier rejection rate.
   *Response:* freeze the corpus and fix extraction — the Day 16 gate exists for this.
2. **Nobody ratifies, so memory goes stale.** The classic KM failure. Chua & Lam (2005)
   distribute KM failure across **technology, culture, content and project management** —
   technology is one of four, and most AI pitches address only that one. *Mitigation:*
   seconds-not-minutes ratification, named owners, provisional records visibly labelled.
3. **Adoption never reaches critical mass.** No retrieval metric detects this. *Detection:*
   repeated-question rate, ratification latency.

Failure modes 1 and 2 are coupled through the same early-warning metric: ratifier rejection
rate.

---

## 16. Next steps

1. **Week 1 — the cheap test.** Notion decision schema, one function, thirty days. Does
   anyone maintain it?
2. **Week 1 — permission-hygiene audit.** Before any ingestion, not after.
3. **Confirm the DPDP employment-purpose basis with counsel.** The single biggest
   feasibility dependency for ingesting employee Slack and transcripts.
4. **Baseline measurement.** Measure D and R before building, so Δ is provable rather than
   asserted.
5. **Pick three high-value decision domains** — sourcing, claims/legal, launch strategy —
   and prove the loop on those before widening.
6. **Then run the 30-day MVP.**

---

## Appendix — Document map

| Document | Contents |
|---|---|
| [`01-problem-and-opportunity.md`](01-problem-and-opportunity.md) | The bottleneck, why scale breaks it |
| [`02-think9-brain.md`](02-think9-brain.md) | Product concept, build-vs-buy |
| [`03-system-architecture.md`](03-system-architecture.md) | Architecture, deterministic/LLM boundary |
| [`04-workflows.md`](04-workflows.md) | Eight workflows traced end to end |
| [`05-architecture-diagrams.md`](05-architecture-diagrams.md) | What each diagram argues |
| [`06-tech-stack.md`](06-tech-stack.md) | Every choice, with rejected alternatives |
| [`07-evaluation.md`](07-evaluation.md) | Metrics, golden set, hard gates |
| [`08-30-day-roadmap.md`](08-30-day-roadmap.md) | Day-by-day |
| [`09-execution-plan.md`](09-execution-plan.md) | Team, CI/CD, rollback |
| [`10-business-impact.md`](10-business-impact.md) | ROI model — no invented numbers |
| [`11-risks-and-guardrails.md`](11-risks-and-guardrails.md) | Risk register, how this fails |
| [`12-product-experience.md`](12-product-experience.md) | UX and decision cards |
| [`13-demo-script.md`](13-demo-script.md) | 5–10 minute demo |
| [`14-video-walkthrough.md`](14-video-walkthrough.md) | Recording script — **no video exists** |
| [`15-executive-summary.md`](15-executive-summary.md) | Non-technical summary |
| [`16-slide-deck-outline.md`](16-slide-deck-outline.md) | 14-slide deck |
| [`research/sources.md`](research/sources.md) | Verified sources + **debunked claims** |
| [`research/research-notes.md`](research/research-notes.md) | Method and verification failures |
| [`prototype/`](prototype/) | Runnable prototype, 146 tests |
| [`diagrams/`](diagrams/) | 10 Mermaid diagrams, all render-verified |

---

*All prototype data is synthetic. No real or confidential Think9 information is
represented anywhere in this submission. No video has been recorded.*
