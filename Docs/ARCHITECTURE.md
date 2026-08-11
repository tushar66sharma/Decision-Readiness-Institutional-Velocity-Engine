# Think9 Brain — Architecture Document

**Think9 AI & Intelligence Challenge · Track 3: "Decision Velocity" & Institutional Memory**

A centralized decision-intelligence layer for a company building 30+ consumer brands
simultaneously.

*This document is self-contained. It covers the problem, the architecture, the agent logic,
the human-in-the-loop checkpoints, the implementation plan, and the evidence — everything the
brief asks for. All prototype data is synthetic; no real Think9 information is represented.*

---

## Contents

| § | Section | Answers |
|---|---|---|
| 1 | [The bottleneck](#1-the-bottleneck) | What is actually slow, and why search does not fix it |
| 2 | [Why this requires an agentic system](#2-why-this-requires-an-agentic-system) | And, more importantly, which 60% of it must *not* be AI |
| 3 | [System overview](#3-system-overview) | The eight layers |
| 4 | [Data sources and ingestion](#4-data-sources-and-ingestion) | Where documents come from, and what happens to them |
| 5 | [Where everything is stored](#5-where-everything-is-stored) | The data model, with live row counts |
| 6 | [Retrieval architecture](#6-retrieval-architecture) | Hybrid search, and why plain vector RAG is insufficient |
| 7 | [Temporal architecture](#7-temporal-architecture) | Bitemporal memory — the distinctive capability |
| 8 | [Agent orchestration](#8-agent-orchestration) | The eight-node state machine |
| 9 | [Human-in-the-loop](#9-human-in-the-loop-checkpoints) | Where a named person is mandatory |
| 10 | [Security and permissions](#10-security-and-permissions) | The predicate, not the prompt |
| 11 | [Cross-brand learning](#11-cross-brand-learning) | Patterns, not copied conclusions |
| 12 | [Built vs designed](#12-what-is-built-versus-what-is-designed) | Verified evidence, and the honest gaps |
| 13 | [Technology stack](#13-technology-stack) | With the rejected options and why |
| 14 | [30-day roadmap](#14-30-day-roadmap) | To a minimum viable version |
| 15 | [Verify it yourself](#15-verify-these-claims-yourself) | Commands and expected output |

---

## 1. The bottleneck

Every brand makes operational decisions weekly — which supplier to contract, whether a claim
can go on pack, how to sequence a launch. Those decisions are made in meetings and Slack
threads.

**The decision survives as an artifact. The reasoning does not.**

The conventional diagnosis is "we can't find things," and the conventional fix is enterprise
search. If that were the problem, the right answer would be to buy Glean and stop. We say so
plainly.

But watch what actually happens. Search returns ten documents in two seconds. The employee
then spends two hours doing the real work: sequencing those documents in time, working out
which are still authoritative, inferring reasoning nobody wrote down, and finding the person
who remembers the rest.

> **The bottleneck is not access to information. It is reconstructing the context required to
> decide.**

That reconstruction cannot be made faster by better ranking, because the structure it needs
does not exist in the source material.

### A decision is not a document

A decision is a *temporal object*:

| Field | Present in source documents? |
|---|---|
| The choice made | Usually |
| The problem being solved | Sometimes |
| **Why — the rationale** | Rarely stated explicitly |
| **The alternatives rejected, and why** | **Almost never written down** |
| The assumptions it rested on | Almost never |
| Who was accountable | Sometimes |
| How long it stayed valid | Never — it is implicit |
| **What actually happened afterwards** | Only knowable months later, in a different document |

The highest-value field in the schema is `alternatives[].why_rejected`, precisely because it
is the one thing no amount of search can recover. It has to be **constructed**, **ratified by
a human**, and **maintained over time**.

### Why this compounds at 30 brands

Brooks' formula `n(n−1)/2` gives **435 pairwise brand-to-brand coordination paths** *(our
arithmetic, not a cited finding)*. Each is a route a lesson could travel and usually doesn't.

The industry evidence is worth stating up front rather than burying:

- **Thrasio** raised over $3B, was valued at $10B in 2021, and filed **Chapter 11 in February
  2024**. The aggregator thesis was that a shared centre produces synergies; at scale they
  inverted into overhead.
- **Mensa Brands'** FY24 filings show **employee costs +35% YoY while advertising spend fell
  38%** — coordination cost growing faster than the activity it supports.
- **P&G**, the best multi-brand operator in the world, shed ~100 brands to keep the 70–80
  producing ~90% of sales.

### And why knowledge doesn't move between brands — it isn't unwillingness

**Szulanski (1996)** studied 271 best-practice transfers across 8 companies. The dominant
barriers were the recipient's **absorptive capacity**, **causal ambiguity** — *nobody can
articulate why it worked* — and an **arduous relationship** between source and recipient.
Motivation was not the problem.

A system that only improves *distribution* addresses none of the three. **Capturing rationale
attacks causal ambiguity directly.** That is the architectural consequence of the research,
and it is why `rationale` and `why_rejected` are first-class schema fields rather than free
text.

> **A note on evidence.** The claim that knowledge workers spend "2.5 hours a day searching"
> appears in most decks on this topic. We traced it: IDC's 2001 paper cited a 1998
> presentation that does not contain the claim, and IDC's own later studies found ~8.8 hours
> *per week*. **We do not use it.** Six other widely-repeated statistics were traced and
> rejected the same way. A decision-intelligence system that launches on fabricated metrics
> has failed its own thesis on day one.

---

## 2. Why this requires an agentic system

"Use AI" is not an architecture. Stating the requirement precisely:

| Requirement | Why deterministic software cannot do it | Why a single LLM call cannot either |
|---|---|---|
| Turn a Slack thread into a decision record | Requires reading intent from informal prose | Needs retrieval, entity resolution, and a ratification workflow |
| Reconstruct a decision spanning 6 documents over 18 months | Requires judgment about relevance and sequencing | Exceeds a single context window; needs permission-scoped retrieval |
| Detect that a decision rests on a superseded policy | Candidate detection *is* deterministic — assessment is not | Requires graph traversal **plus** temporal logic **plus** semantic judgment |
| Generalize a brand learning without leaking brand specifics | Abstraction requires judgment | Requires a human ratification gate the model cannot provide itself |

### The more important half: what must NOT be AI

**This is the most important table in the document.** Using an LLM where deterministic code
suffices adds latency, cost and nondeterminism while removing testability. Getting this
boundary wrong is the most common failure in AI architecture proposals.

| Concern | Implementation | Why |
|---|---|---|
| Permission filtering | **Deterministic SQL** | Correctness is binary and must be testable |
| Temporal validity (`as_of`) | **Deterministic SQL** over time ranges | Date comparison requires no inference |
| Supersession traversal | **Deterministic** recursive CTE | A graph walk, not a judgment |
| Rank fusion (RRF) | **Deterministic** arithmetic | Published formula |
| Citation linkage | **Deterministic** ID mapping | Must never be hallucinated |
| Audit logging | **Deterministic** middleware | Compliance requirement |
| Retrieval planning | **Rules** | Intent → retriever mix is a lookup, not a decision |
| Contradiction *candidate detection* | **Deterministic** | Same scope + overlapping validity + differing outcome is a SQL query |
| Entity / alias resolution | Dictionary + fuzzy first; **LLM only on ambiguity** | Cheap path first |
| **Query understanding** | **LLM** | Genuine natural-language ambiguity |
| **Decision extraction** | **LLM** | Requires reading intent from informal prose |
| **Contradiction *assessment*** | **LLM** | Semantic conflict needs judgment |
| **Answer synthesis** | **LLM** | Natural-language generation |
| **Cross-brand generalization** | **LLM + human ratification** | Abstraction requires judgment; stakes require a human |

Note the contradiction pattern specifically: **deterministic code finds candidate pairs; the
LLM only assesses whether a pair genuinely conflicts.** This keeps the expensive,
nondeterministic step on a handful of candidates instead of running it across the corpus.

---

## 3. System overview

Eight layers, shipped as **one deployable**:

```text
1  Source Systems      Drive · Slack · transcripts        (MVP: 3 sources only)
2  Connector Layer     incremental sync + ACL extraction  (fail closed)
3  Ingestion           parse · PII · injection scan · chunk · ACL projection · embed
4  Decision Extraction async write path → HUMAN RATIFICATION → memory
5  Knowledge Store     PostgreSQL 18: decisions · evidence · vectors · lexical · lineage
6  Query Orchestrator  explicit 8-node state machine
7  Platform Services   permissions · model gateway · audit · observability · eval
8  Experience          decision cards · ratification queue
```

![Figure 1 — System architecture: eight layers, one deployable](diagrams/rendered/system-overview.png)

*Figure 1 — System architecture: eight layers, one deployable. Mermaid source: [`diagrams/architecture.mmd`](diagrams/architecture.mmd) — regenerate with `npx @mermaid-js/mermaid-cli -i diagrams/architecture.mmd -o diagrams/rendered/system-overview.png`.*

### Why a modular monolith

Splitting into services on day one would mean four deploy pipelines, four on-call surfaces,
and a distributed transaction across the ratification write path — to serve a system with no
proven users. Modules are separated by **interface**, not by network.

The seams are real and identified; we simply have not cut them. Each has a stated trigger:

| Becomes a service when | Trigger |
|---|---|
| Ingestion / extraction workers | Extraction throughput becomes the bottleneck (most likely first) |
| Permission service | Adopting a Zanzibar-style store (SpiceDB / OpenFGA) for `ListObjects` at scale |
| Retrieval service | Reranking requires GPU, or query volume needs independent scaling |
| Model gateway | Multi-provider routing or per-team cost attribution |

---

## 4. Data sources and ingestion

### There is deliberately no upload button

Nothing is manually uploaded. **Connectors sync automatically**, and they carry the source
system's permissions with the content.

Two reasons, both load-bearing:

1. **Manual upload depends on someone remembering.** A knowledge system that requires busy
   people to remember to feed it dies within a quarter. This is the single most common failure
   mode for knowledge management, and it is a design problem, not a discipline problem.
2. **Upload destroys the ACL.** A file in Drive already carries permissions — who may read it.
   The connector extracts those. A manual upload arrives with no permission context at all, so
   the system cannot know the file was confidential. If the ACL cannot be resolved, the
   document is **quarantined and never indexed** — fail closed.

![Figure 2 — Ingestion: connector to ratified memory, fail closed at the ACL gate](diagrams/rendered/data-ingestion.png)

*Figure 2 — Ingestion: connector to ratified memory, fail closed at the ACL gate. Mermaid source: [`diagrams/data-ingestion.mmd`](diagrams/data-ingestion.mmd) — regenerate with `npx @mermaid-js/mermaid-cli -i diagrams/data-ingestion.mmd -o diagrams/rendered/data-ingestion.png`.*

### Why only three sources at the start

The make-or-break variable is **extraction precision**. Below roughly 70%, users stop trusting
the system and it becomes a document graveyard — the historical failure mode of every
knowledge-management initiative. Prove precision on a narrow, high-signal corpus **before**
widening the funnel. WhatsApp is where many real decisions actually happen, and it is
deliberately last: it needs a legal and consent review first.

### What a document becomes

A worked example from the prototype corpus. `doc_001` is a 2,287-character meeting note:

```text
doc_001  "Vanya — Extract sourcing review (amla + bhringraj)"
   │  frontmatter carries: brand, domain, occurred_on, acl_groups, sensitivity
   ▼
doc_001#c0    chars     0 –  752
doc_001#c1    chars   602 – 1404      ← overlaps the previous chunk by 150 chars
doc_001#c2    chars  1254 – 2064
doc_001#c3    chars  1914 – 2287
```

**Why chunks:** a question needs the one paragraph containing the answer, not a three-page
document. Citations land on coherent passages.

**Why overlap:** so a sentence spanning a boundary appears whole in one chunk rather than
truncated in both.

Across the corpus: **11 documents → 36 evidence units.**

---

## 5. Where everything is stored

Everything persistent lives in **PostgreSQL 18 + pgvector** — one datastore, 15 tables. Live
row counts from the running instance:

| Table | Rows | What it holds |
|---|---|---|
| `document` | 11 | One row per source file, with its ACL |
| `evidence_unit` | 36 | **Chunks — the retrievable context.** Text + vector + tsvector + ACL |
| `decision` | 8 | Structured decision records, bitemporal |
| `decision_evidence` | 34 | Which evidence supports which decision |
| `decision_lineage` | 4 | PROV-O edges: `wasRevisionOf`, `wasDerivedFrom` |
| `generalized_learning` | 2 | Cross-brand patterns, brand-redacted |
| `learning_source` | 3 | Which decisions a learning was derived from |
| `person` / `access_group` / `group_member` | 10 / 7 / 25 | Identity and group membership |
| `audit_log` | append-only | Every query: who, what scope, which records |
| `decision_event` | append-only | The immutable substrate |
| `agent_run` / `agent_run_step` | — | Durable orchestration state, queryable for audit |
| `brand` | 3 | Brand metadata |

### One chunk, exactly as stored

```text
evidence_id      doc_001#c0
doc_id           doc_001
brand_id         vanya
domain           sourcing
occurred_on      2024-11-08
acl_groups       ['g_sourcing', 'g_vanya']     ← the permission, on this row
content          "# Extract sourcing review — Vanya launch scale-up..."
char_start       0
char_end         752
embedding        vector(384)                    ← dense retrieval
lexical          tsvector, GENERATED ALWAYS     ← lexical retrieval
```

Three things live together on one row: **the text, its meaning vector, and who may read it.**

### Two different things are called "context" — the distinction matters

| | Persistent memory | The per-query context window |
|---|---|---|
| **Where** | PostgreSQL tables above | Assembled in memory, sent to the model, discarded |
| **Lifetime** | Grows and is maintained | Milliseconds |
| **Stored?** | Yes | **No** — but `audit_log` records exactly which records entered it |

So "what did the AI see when it answered Priya on 3 March?" is an answerable question, without
retaining the prompt itself.

### The ACL is a constraint, not a convention

Every content table carries `acl_groups TEXT[]` **and refuses rows without one**:

```sql
CONSTRAINT evidence_acl_not_empty CHECK (cardinality(acl_groups) > 0)
```

Verified on the live database:

| Table | Rows | Rows without an ACL |
|---|---|---|
| `document` | 11 | **0** |
| `evidence_unit` | 36 | **0** |
| `decision` | 8 | **0** |
| `generalized_learning` | 2 | **0** |

An empty ACL means **invisible**, never public — mirroring Elastic's documented default. A
row that cannot be permissioned cannot be inserted.

### Why ACLs are duplicated onto chunks rather than joined

This is the detail that separates a system that leaks from one that doesn't.

Retrieval runs against **chunks**, not documents. If the permission lives only on the parent
document, a chunk-level search returns chunk references that were never filtered. Embeddings
inherit no permissions on their own. Microsoft documents this exact hazard for Azure AI
Search: if a skillset chunks documents, ACL fields **must** be projected onto the chunk rows.

**This is where most home-grown RAG systems leak.**

---

## 6. Retrieval architecture

### Why plain vector RAG is insufficient — with evidence, not assertion

**1. Dense retrieval fails on exactly the terms that matter operationally.** BEIR (NeurIPS
2021), across 18 datasets in strict zero-shot conditions, measured DPR at **−47.7% relative to
BM25**. Its companion finding is decisive here: **in-domain performance does not predict
out-of-domain generalization** — and 30 brands means 30 vocabularies of SKUs, campaign
codenames and supplier names no public embedding model ever trained on.

Microsoft's own published table shows the failure's *shape*:

| Query type | Keyword | **Vector** | Hybrid | Hybrid + semantic rerank |
|---|---|---|---|---|
| **Keyword queries** | **79.2** | **11.7** | 61.0 | 66.9 |
| Concept seeking | 39.0 | 45.8 | 46.3 | 59.6 |

A ~6.8× gap. Dense retrieval does not degrade gracefully on identifiers — it fails
confidently. Read honestly, that table also shows **hybrid alone barely beats vector alone**
on most rows; the large gains come from reranking. **Hybrid buys robustness on the tail;
reranking buys precision on the head.** We do not claim hybrid alone is a large average win,
because the vendor's own data refutes that.

**2. Vectors have no notion of authority over time.** Cosine similarity will happily rank a
superseded 2024 decision above the 2025 record that replaced it.

**3. Vectors have no notion of permission,** and naive post-filtering destroys recall.

### The pipeline

```text
Query → QuerySpec (LLM) → permission scope (deterministic)
     → parallel retrieval, each pre-filtered by scope AND time:
          · lexical    (tsvector GIN, text_to_or_tsquery, ts_rank_cd)
          · dense      (pgvector HNSW)
          · structured (direct DecisionRecord lookup)
     → RRF fusion → [optional cross-encoder rerank]
     → graph expansion (recursive CTE: lineage, evidence, related)
     → temporal validation → permission re-check → evidence set → synthesis
```

### We do not call Postgres FTS "BM25"

`ts_rank` / `ts_rank_cd` have **no IDF, no term-frequency saturation, and no document-length
normalization** — the three properties that define BM25. PostgreSQL's own documentation states
*"it is impossible to produce a fair normalization."* We therefore call it **cover-density
ranking**.

The Phase-2 upgrade is **`pg_textsearch`** (PostgreSQL licence, PG17/18), which provides true
BM25. **ParadeDB's `pg_search` was evaluated and rejected on licensing** — AGPLv3 is an
enterprise non-starter. Documenting a rejected option with its reason is more useful than
silently omitting it.

### Rank fusion, and the k=60 cargo cult

RRF: `score(d) = Σ wᵢ / (k + rankᵢ(d))`.

Its real virtue is **score-scale independence** — lexical scores and cosine similarities are
not commensurable, so summing them is meaningless. RRF fuses *ranks*, sidestepping
normalization entirely, and is **unsupervised**, which matters when Think9 has zero labelled
relevance judgements on day one.

On the constant: Cormack et al. (2009) wrote that **"k = 60 was fixed during a pilot
investigation and not altered during subsequent validation."** Their own sensitivity table
peaks at **k=80**. So k=60 is a pilot-study artifact, not a theoretical constant. We expose
`rrf_k` and the per-retriever weights as **tuned configuration**, which also gives evaluation
a knob.

### The filtered-ANN trap

pgvector's documentation is explicit: with an approximate index, filtering is applied **after**
the index scan. *"If a condition matches 10% of rows, with HNSW and default `hnsw.ef_search`
of 40, only 4 rows will match on average."*

Since **every** query here is filtered by brand and permission, naive post-filtering would
silently return almost nothing. Mitigations, all applied:

1. `hnsw.iterative_scan = relaxed_order` (safe because we rerank downstream)
2. `hnsw.ef_search = 100` at session level
3. B-tree indexes on every metadata column used in a filter
4. Vector index partitioned per brand, so cross-brand leakage requires crossing a physical
   boundary rather than just a predicate

### A defect worth documenting

The lexical query was originally built with `websearch_to_tsquery`, which joins terms with
**AND**. The question *"Why did we stop using Meridian Botanicals?"* became
`'stop' & 'use' & 'meridian' & 'botan'` — requiring all four lexemes in one chunk. It matched
**0 of 36 chunks**. The lexical retriever contributed nothing and "hybrid" retrieval was
silently **dense-only**: the exact failure this section argues against, inside the function
written to prevent it.

Fixed with a `text_to_or_tsquery()` helper that routes through `to_tsvector` first —
inheriting stemming and the stopword list rather than ORing raw words — and leaves
`ts_rank_cd` to rank. Matches went **0 → 18 of 36**.

**How it survived:** the existing check asserted only that the right document appeared in the
top 3, which dense retrieval alone satisfies. A check that the surviving half of a system can
pass alone cannot detect that the other half is dead. It was found by running the same
questions through two independent storage backends and comparing — §12.

---

## 7. Temporal architecture

**This is the most distinctive capability, and no document-search product has it.**

Two independent axes. We use Fowler's naming in the UI because *"valid time / transaction
time"* was found to confuse non-engineers:

- **Valid time** (*actual time*) — when the decision **governs the business**. Can be
  backdated or future-dated.
- **Transaction time** (*record time*) — when Think9 **believed** it. Immutable.

![Figure 3 — Bitemporal memory: one question, three correct answers](diagrams/rendered/temporal-memory.png)

*Figure 3 — Bitemporal memory: one question, three correct answers. Mermaid source: [`diagrams/temporal-memory.mmd`](diagrams/temporal-memory.mmd) — regenerate with `npx @mermaid-js/mermaid-cli -i diagrams/temporal-memory.mmd -o diagrams/rendered/temporal-memory.png`.*

Q3 is the one that ordinary systems cannot answer at all. It is also the question that matters
in a post-mortem: *were we negligent, or did we decide reasonably on what we knew?*

### What Postgres gives us, and what it does not

**PostgreSQL 18 added native `WITHOUT OVERLAPS`.** So *"no two authoritative decisions for the
same scope may overlap in valid time"* is enforced by the **database**:

```sql
CONSTRAINT decision_no_valid_overlap
    EXCLUDE USING GIST (scope_key WITH =, valid_range WITH &&, recorded_range WITH &&)
    WHERE (status = 'active')
```

Demonstrated rather than asserted — attempting an overlapping insert:

```
ERROR: conflicting key value violates exclusion constraint "decision_no_valid_overlap"
```

**Postgres provides nothing for transaction time.** The PG19 development docs state system
time *"can be emulated using triggers or external extensions."* Any proposal claiming
"Postgres does bitemporal out of the box" is wrong. That axis is ours, maintained via a
`BEFORE UPDATE/DELETE` trigger that rejects mutation outright.

### Invariants

1. **Nothing is `UPDATE`d for semantic change.** A revision closes the prior `recorded_range`
   and inserts a new row.
2. **Authoritativeness is derived, never stored.** A decision is authoritative at (valid *V*,
   recorded *R*) iff its ranges contain *V* and *R* and no `wasRevisionOf` successor is itself
   authoritative at (*V*, *R*).
3. **`supersedes` ≠ `amends`.** Supersedes: predecessor becomes non-authoritative. Amends:
   predecessor stays authoritative, refined. A single boolean is insufficient — a distinction
   the ADR community learned the hard way.
4. **Supersession must cascade, not merely annotate.** Decisions that *cited* an invalidated
   decision must be re-evaluated. This is the seeded Solstice SPF case: a pack claim approved
   in January 2026 rests on a legal standard replaced in June 2025. Nobody noticed at the time;
   the system notices, and routes it to Legal rather than deciding the matter itself.

Lineage uses **W3C PROV-O** (`prov:wasRevisionOf`, `prov:wasDerivedFrom`) rather than a
bespoke ontology nobody else can read.

### Why authority is resolved before the model sees anything

The EMNLP 2024 *Knowledge Conflicts for LLMs* survey establishes that models handle
**inter-context conflict** — two retrieved sources contradicting each other — unreliably.
Retrieving a superseded decision alongside its replacement is textbook inter-context conflict.
**We never hand the model both records and hope.** The retrieval layer resolves authority
deterministically and passes the authoritative record plus an explicit flag.

### Why not a graph database

Traversals here are shallow and bounded: authoritative-decision-for-scope, supersession chain
(typically 2–5 hops), decisions-citing-this-evidence. Recursive CTEs over an indexed edge table
handle these comfortably. A dedicated graph DB buys index-free adjacency for deep traversal we
do not perform, at the cost of a second datastore with its own consistency, backup and — most
importantly — its own temporal semantics.

**We also declined Graphiti**, despite it being the closest off-the-shelf match, because it
backs onto Neo4j / FalkorDB / Neptune and **not Postgres**. Adopting it would split the source
of truth and forfeit PG18's `WITHOUT OVERLAPS`. Its four-timestamp edge model remains our
design template. Revisit on evidence: p95 traversal beyond ~6 hops, or cross-brand similarity
traversal becoming a primary workload.

---

## 8. Agent orchestration

Eight nodes in an **explicit state machine**, not a free-roaming agent loop.

| # | Node | Type | Must not act when |
|---|---|---|---|
| 1 | Query Understanding | LLM | — (falls back to keyword mode on failure; never blocks) |
| 2 | Permission Resolution | Deterministic | **Never skipped. Fail closed.** |
| 3 | Retrieval Planning | Rules | — |
| 4 | Evidence Retrieval | Hybrid | — |
| 5 | Context Reconstruction | Det. + LLM | Insufficient evidence → **abstain** |
| 6 | Temporal Validation | Deterministic | **Never skipped** |
| 7 | Contradiction Assessment | Det. + LLM | No candidate pairs → skip entirely |
| 8 | Synthesis & Confidence | LLM + rules | Below evidence floor → abstain and say so |

![Figure 4 — The eight-node state machine](diagrams/rendered/agent-orchestration.png)

*Figure 4 — The eight-node state machine. Mermaid source: [`diagrams/agent-orchestration.mmd`](diagrams/agent-orchestration.mmd) — regenerate with `npx @mermaid-js/mermaid-cli -i diagrams/agent-orchestration.mmd -o diagrams/rendered/agent-orchestration.png`.*

Separate **write-path** agents (Ingestion, Decision Extraction, Generalization) run
asynchronously and always terminate at a human ratification queue.

### A real trace, from the running system

```text
[query_understanding]     intent=decision_reconstruction brand=None domain=None
[permission]              person=p_priya scope=['g_all','g_leadership','g_sourcing']
[retrieval_planning]      plan={'w_lexical': 1.4, 'w_dense': 0.8, 'limit': 12}
[retrieval]               evidence=12 decisions=8 learnings=0
[context_reconstruction]  relevant_decisions=['dec_001','dec_002','dec_007']
[temporal]                as_of_valid=2026-08-10 authoritative=['dec_002','dec_007']
[contradiction]           no candidate pairs — node skipped
[synthesis]               confidence=high review=False
```

Note the ordering: **permission resolves before retrieval**, not after. That is a correctness
property with its own test.

### Why a state machine and not a framework

Anthropic's guidance distinguishes **workflows** ("LLMs and tools orchestrated through
predefined code paths") from **agents** ("LLMs dynamically direct their own processes"), and
advises adding complexity "only when it demonstrably improves outcomes." This query path is a
fixed DAG with one conditional branch. That is a workflow.

We evaluated **LangGraph** and declined it for the MVP:

- It pulls `langchain-core<2` plus four `langgraph-*` packages — a large, fast-moving
  dependency surface for orchestration that is ~200 lines.
- Its headline value is checkpointing. **We already run PostgreSQL**, and `agent_run` +
  `agent_run_step` tables give durable state that is additionally *queryable* for audit and
  trace correlation — which opaque checkpoint blobs are not.
- Its `interrupt()` **re-runs the node from the top on resume**, so any pre-interrupt side
  effect must be idempotent — a real foot-gun for nodes that write or call an LLM.

**Mitigation that keeps the door open:** nodes are written with a LangGraph-shaped contract —
`async def node(state) -> dict` returning a partial-state patch, plus a pure router per branch
point. Migration later is mechanical. This converts *"we didn't use the framework"* into *"we
deliberately kept the framework optional."*

### On multi-agent decomposition — the honest reading

Anthropic reports a multi-agent research system outperforming single-agent by **90.2%** on an
internal eval — but also that multi-agent uses **~15× the tokens of chat**, and that **token
usage alone explains 80% of performance variance** on BrowseComp. Much of the "multi-agent
advantage" is buying more inference. Meanwhile Cognition's *Don't Build Multi-Agents* argues
from production experience that dispersed decision-making without shared context produces
conflicting implicit decisions.

The two reconcile once the axis is visible: **Anthropic's win case is read-only, parallel,
low-dependency research; Cognition's failure case is write-heavy, high-dependency
construction.** Our design rule follows:

> **Parallelize retrieval and per-source analysis. Serialize synthesis through a single agent
> holding full context.**

Routine single-brand queries must never pay 15×.

---

## 9. Human-in-the-loop checkpoints

**The controlling principle: AI proposes, a named human disposes.**

![Figure 5 — Human-in-the-loop: what the AI may do alone, and what it may not](diagrams/rendered/human-in-the-loop.png)

*Figure 5 — Human-in-the-loop: what the AI may do alone, and what it may not. Mermaid source: [`diagrams/human-in-loop.mmd`](diagrams/human-in-loop.mmd) — regenerate with `npx @mermaid-js/mermaid-cli -i diagrams/human-in-loop.mmd -o diagrams/rendered/human-in-the-loop.png`.*

### Four design rules that keep this sustainable

These matter more than the model. Historical knowledge-management systems failed as document
graveyards, and the mitigation is accountable curation, not a better model.

1. **Ratification must cost seconds, not minutes.** One-click accept from Slack. If it takes
   five minutes, nobody does it, and memory goes stale — the #1 KM failure mode.
2. **Route to a person, never a queue.** Unowned queues are where records go to die.
3. **Silence is not consent.** Unratified records stay `provisional` and are labelled as such
   in every response. The seeded corpus contains the counter-example deliberately: *"no
   response from Legal; proceeded to print"* — exactly the failure we must not automate.
4. **Show the cost of not ratifying.** Surface how many queries hit provisional records the
   owner has not confirmed.

### Guarding against automation bias

- Confidence is displayed, never implied
- Evidence strength is stated plainly — if *n*=1, the interface says *n*=1
- **Abstention is a first-class outcome**, not an error path
- Every claim links to a retrievable source; uncited assertions are suppressed rather than
  shown with a disclaimer
- **Dissent is recorded** — if a participant disagreed, that survives in the record

### Verified in the running system

Asking *"Is the Solstice SPF 50 claim still valid?"* returns:

```json
{
  "needs_human_review": true,
  "review_reason": "Contradiction detected — routed to the domain owner.
                    The system flags; it does not adjudicate.",
  "confidence": "low",
  "contradictions": 1
}
```

---

## 10. Security and permissions

### Permission propagation, source to response

```text
source ACL → connector (fail closed if ACL fetch fails)
           → normalize to relation tuples, GROUP-grain not user-enumerated
           → ⚠ PROJECT ACLs ONTO EVERY CHUNK
           → index with permission_version stamp; vector index partitioned per brand
           → retrieval: predicate pushed INTO the SQL — pre-filter, never post-filter
           → context assembly: re-check; stale permission_version → drop and refetch
           → response: re-verify at citation-render time + immutable audit write
```

Three details carry most of the weight.

**Chunking silently drops ACLs.** Covered in §5. This is where most home-grown RAG systems
leak.

**Pre-filter, never post-filter.** Post-trimming after top-*k* both leaks information via
result counts and destroys recall. Azure's own docs warn that a security filter is *"just a
string used in a filter expression"* — a convention, not a boundary. Filters are injected
server-side; **the client never supplies them**, and identity comes from the session header,
never the request body, so a prompt-injected instruction cannot escalate by naming an
identity.

**Re-check at assembly answers Zanzibar's "new enemy" problem.** An employee moves from Brand
A to Brand B and is removed from a channel; a naive index still serves them content posted
afterwards. A permission-version staleness SLO with re-check on assembly closes this.

### The predicate

```sql
WHERE e.acl_groups && %(scope)s::text[]      -- inside the query, not after it
```

Demonstrated with a negative control — the same question, two identities:

| Identity | Decisions returned | `doc_009` visible? |
|---|---|---|
| Dev Sharma (brand team) | 1 | **No** |
| Vikram Nair (leadership) | 2 | **Yes** |

The second row is the control. Without it, the first proves nothing — it would pass even if
the record simply did not exist. **A test that can only pass is not a test.**

### Prompt injection: the honest position

Think9 Brain has, by construction, two legs of Willison's **lethal trifecta** — private data
access and untrusted-content exposure. Every Slack message and transcript across 30 brands,
including anything touched by contractors or shared channels, is attacker-authorable text that
will enter a context window. **Our posture therefore reduces largely to controlling the third
leg: egress.**

The Slack AI case (PromptArmor, 2024) is directly on point because we ingest Slack: an
attacker posts injection text in a public channel they alone inhabit, it is retrieved into the
same context as the victim's private data, and the model is induced to render a link carrying
secrets. **Slack rejected the report, calling the retrieval scope "intended behavior."** The
risk cannot be outsourced to the platform.

Controls that work:

- Synthesis node has **no tool access and no network egress**; egress allowlist as a
  capability grant
- **No auto-rendered markdown images or external links** — closes the documented exfiltration
  channel; strict CSP
- **LLM Map-Reduce** — one sandboxed sub-agent per document with constrained structured
  output, so a poisoned document is contained
- **Plan-Then-Execute** — the plan is fixed before untrusted data is seen

What does **not** work, stated openly: injection-detection classifiers as a primary control.
Willison: *"95% is very much a failing grade."* Anthropic's own data shows ~0.1% attack success
single-attempt rising to **5–6% after 100 adaptive attempts**, concluding that model-layer
protection *"can't stand alone."* CaMeL demonstrates provable resistance at a measured cost of
**~7 points of task success (77% vs 84% on AgentDojo)**.

**We limit blast radius. We do not claim immunity.**

### It cannot fix bad permission hygiene — it exposes it

Microsoft's own M365 Copilot deployment blueprint has *"Remediate oversharing"* as its **first
pillar**. The mechanism matters more than any statistic: Copilot does not bypass permissions,
it respects them exactly — and retrieval removes the security-through-obscurity that was
previously load-bearing. **A permission-hygiene audit must precede go-live.**

---

## 11. Cross-brand learning

The naive version of this feature is actively harmful. A system that says *"Brand A did X,
so do X"* propagates conclusions stripped of the conditions that made them work.

What transfers is a **generalized pattern**, brand-redacted, with mandatory context:

| Field | Purpose |
|---|---|
| `pattern` | The lesson, with brand identifiers stripped |
| `conditions_held` | When it worked |
| `conditions_may_not_hold` | **When it might not** — shown alongside, never hidden |
| `what_did_not_transfer` | The part that failed to generalize |
| `evidence_strength` | If *n*=1, it says *n*=1 |
| `ratified_by` / `ratified_on` | **Mandatory** — a named human |

Ratification is non-negotiable here specifically because a generalization is an **abstraction
claim**. Getting it wrong propagates a false lesson to 29 other brands — the blast radius is
the entire portfolio, which is exactly why the model does not get to publish one alone.

The UI presents a **context-difference panel** that argues *against* naive copying. In the
prototype, a cross-brand precedent query returns `EVIDENCE: LOW`, `SOURCE BRAND REDACTED`, and
a *"Read this before applying it"* panel — and the confidence on that answer is deliberately
**low**, because one measured arm is not a controlled comparison.

---

## 12. What is built versus what is designed

The brief asks for a proof of concept. Being precise about which parts are running code and
which are design is more useful than a blanket claim.

### Built and verifiable — the read path

| Capability | Evidence |
|---|---|
| 8-node agent orchestration | Runs; full trace exposed per query |
| Permission enforcement + negative control | 19 tests, incl. 2 controls; hard-fails the build |
| Bitemporal reasoning and as-of resolution | 20 tests |
| Supersession chains (recursive CTE) | Verified in SQL |
| Contradiction detection + routing to a human | Live: `needs_human_review: true` |
| Abstention | 2 eval cases |
| Cross-brand transfer with context panel | 3 eval cases |
| Hybrid retrieval | Both storage backends |
| Two interchangeable storage backends | In-memory + PostgreSQL 18, parity-verified |
| Immutable audit log | Every query recorded with the scope applied |
| Working UI | 5 demo scenarios |

```
146 tests passed                       (with PostgreSQL running)
119 passed, 27 skipped                 (no database — the offline default)
Evaluation:      20/20 cases (100%)    permission leakage 0 — build-failing
PostgreSQL 18:   VERDICT PASS          10/10 constraint tests
Backend parity:  VERDICT PASS          the two backends are interchangeable
```

### Designed, not built — the write path

| Not built | Consequence | Where it lands |
|---|---|---|
| **Connectors** (Drive / Slack / transcripts) | Prototype reads a folder | Days 4–7 |
| **Decision extraction agent** | Records ship as pre-ratified fixtures. **This is the single biggest unbuilt piece** | Days 15–21, gated at Day 16 |
| **Ratification queue UI** | The gate is designed and `needs_human_review` fires at query time; there is no accept/reject endpoint | Days 15–21 |

**Extraction precision on real documents is the largest unknown in this proposal**, and no
synthetic corpus could establish it. That is why the roadmap gates on it rather than assuming
it.

### What building the second backend exposed

Writing a second implementation of the same interface was worth more than the feature.

- The `Store` protocol **declared three methods while the agent graph called nine**, and the
  API reached into two backend-specific attributes on top of that. An interface that
  understates its own surface is not a seam — the second implementation discovers the real
  contract by crashing.
- Comparing both backends on the same questions found the **dead lexical retriever** in §6.
- `timestamptz` normalises to UTC on write, discarding the authored offset — so the two
  backends agreed on the instant and disagreed on the **date shown to the user**: 14 November
  instead of 15.

Thirteen defects are documented in total, **grouped by the layer that caught each**: three by
the test suite, three by actually running PostgreSQL, six by a human clicking through the UI,
and one by making the two backends check each other.

The grouping is the point. Bugs 7–12 were live while the entire automated suite reported
green, because they were failures of *relevance* and *presentation* — the API returned correct
JSON every time. An assertion-based suite is structurally unable to catch *"this alert is
technically true but fires so often that users will learn to ignore it."*

**A verification that cannot fail is not a verification.** That is the same argument this
proposal makes for why a named human ratifies every decision record.

---

## 13. Technology stack

| Layer | Choice | Why |
|---|---|---|
| Database | **PostgreSQL 18** | Native `WITHOUT OVERLAPS` — the temporal invariant becomes a database guarantee. The version number is the reason, not a default |
| Vector search | **pgvector 0.8.6**, HNSW | One datastore. No second consistency domain |
| Lexical search | Postgres FTS (`ts_rank_cd`) | Cover-density ranking — **not** BM25; `pg_textsearch` is the Phase-2 path |
| API | **FastAPI** + Pydantic | JSON-first, so a frontend swap is a client change |
| Orchestration | **~200 lines of explicit state machine** | LangGraph evaluated and declined (§8); nodes keep a LangGraph-shaped contract |
| LLM | Provider-abstracted gateway | The model ID is **one config value**; swapping vendors touches no code |
| Embeddings | Config-driven, `EMBEDDING_DIM` never hardcoded | Provider swap is a migration parameter, not a rewrite |
| Driver | **psycopg 3** | Binary wheels on Windows; no build toolchain |
| Frontend | Server-rendered, no build step (prototype) | Next.js + TypeScript in production |
| Observability | OpenTelemetry | GenAI semconv is at **"Development" status** — we emit `gen_ai.*` behind one helper and do **not** claim standards compliance |

### Deliberately not built

| Not built | Why |
|---|---|
| Knowledge graph / GraphRAG | GraphRAG-Bench (independent): *"GraphRAG frequently underperforms vanilla RAG on many real-world tasks."* Microsoft's own LazyGraphRAG reports indexing at **0.1%** of full GraphRAG's cost, effectively conceding eager graph indexing was indefensible |
| Dedicated graph database | Shallow traversals; recursive CTEs suffice (§7) |
| Graphiti | No Postgres backend; splits the source of truth (§7) |
| LangGraph | Dependency cost without capability for a fixed 8-node DAG (§8) |
| Microservices | No proven users yet (§3) |
| Fine-tuned models | No training data until the ratification loop has run |
| Cross-encoder reranking **on by default** | Real latency cost; ships flag-gated, top-20 only |
| ORM (SQLAlchemy) | It would hide the permission predicate — the one thing that must stay visible |

The prototype runs **offline, deterministically, with no API key and no model download.**

---

## 14. 30-day roadmap

To a minimum viable version, with two hard gates.

| Days | Phase | Deliverable |
|---|---|---|
| **1–3** | Validation & permission audit | Metrics baseline, architecture sign-off, **permission-hygiene audit** |
| **4–7** | Data model & first ingestion | PG18 schema, sample data, connectors against real sources |
| **8–14** | Retrieval & decision memory | Hybrid retrieval, bitemporal decision store |
| **15–21** | Agents & human approval | Agent graph, temporal reasoning, contradictions, **ratification queue** |
| **22–26** | Frontend | Search, decision cards, evidence, confidence |
| **27–30** | Evaluation & deploy | Eval harness, security review, observability, demo |

### The two hard gates

| Gate | Day | Fails if | Consequence |
|---|---|---|---|
| **Extraction precision** | 16 | Precision on real documents is below the trust threshold | Stop and re-scope. Do not widen sources |
| **Permission leakage** | Continuous | Any leak in the eval harness | **Build fails.** Not a warning |

### Day 1 is not a build task

The first recommendation is a **Notion database and a thirty-day observation** — record
decisions manually, see whether anyone maintains them, before any platform is built.

This is deliberate. The proposal's central risk is not technical. It is whether anyone
ratifies decision records. **Failure mode 2 — nobody ratifies, memory goes stale — has
historically killed knowledge-management systems regardless of their technology.** Thirty days
of manual observation is far cheaper than discovering it in month four.

### Phased scope beyond the MVP

- **Weeks 7–16** — additional sources, reranking benchmarked, Slack surface, permission
  service extraction
- **Months 5–12** — cross-brand similarity at portfolio scale, fine-tuned extraction once the
  ratification loop has produced training data

---

## 15. Verify these claims yourself

Nothing here needs an API key, an internet connection, or a paid service.

```bash
cd prototype
pip install -r requirements.txt

python scripts/demo.py            # five scenarios
python -m pytest tests -q         # expect 119 passed, 27 skipped
python eval/run_eval.py           # expect 20/20, VERDICT: PASS

uvicorn app.main:app --app-dir backend      # UI at localhost:8000
```

With PostgreSQL (optional — it runs locally in Docker; there is no API key, the password is
whatever you set in `.env`):

```bash
docker compose up -d db
python scripts/seed_pg.py
python scripts/verify_pg.py        # end-to-end, in the real database
python scripts/verify_parity.py    # both backends compared field by field
python -m pytest tests -q          # expect 146 passed

docker exec -i prototype-db-1 psql -U think9 -d think9 -f - < db/verify_constraints.sql
```

### The most convincing test takes two minutes

Open the UI, pick **Dev Sharma** from the dropdown, ask *"What is our contribution margin
floor?"* — then ask the **same question** as **Vikram Nair**.

Dev gets one decision. Vikram gets two, including the 18% threshold. The filter is a database
predicate, not a prompt instruction — and the second half is the negative control that stops
the first half from proving nothing.

---

## Appendix — where the detail lives

| Topic | Document |
|---|---|
| Full proposal | [`FINAL-REPORT.md`](FINAL-REPORT.md) |
| Problem analysis | [`01-problem-and-opportunity.md`](01-problem-and-opportunity.md) |
| Architecture detail | [`03-system-architecture.md`](03-system-architecture.md) |
| Eight workflows, traced end to end | [`04-workflows.md`](04-workflows.md) |
| Tech stack rationale | [`06-tech-stack.md`](06-tech-stack.md) |
| Evaluation methodology | [`07-evaluation.md`](07-evaluation.md) |
| Day-by-day roadmap | [`08-30-day-roadmap.md`](08-30-day-roadmap.md) |
| Risks and failure modes | [`11-risks-and-guardrails.md`](11-risks-and-guardrails.md) |
| Sources, and 7 debunked claims we refused to use | [`research/sources.md`](research/sources.md) |
| Requirement-by-requirement verification | [`FINAL-CHECKLIST.md`](FINAL-CHECKLIST.md) |
| Prototype, tests, schema | [`prototype/`](prototype/) |

---

*All prototype data is synthetic. No real or confidential Think9 information is represented.*
