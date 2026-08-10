# 03 — System Architecture

Diagram: [`diagrams/architecture.mmd`](diagrams/architecture.mmd)

---

## 1. Shape of the system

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

### Why a modular monolith

The MVP is a modular monolith, and this is a considered choice rather than a shortcut.
Splitting into services on day one would mean four deploy pipelines, four on-call surfaces,
and a distributed transaction across the ratification write path — to serve a system with no
proven users. Modules are separated by **interface**, not by network.

The seams are real and identified; we simply have not cut them. Each has a stated trigger:

| Becomes a service when | Trigger |
|---|---|
| Ingestion / extraction workers | Extraction throughput becomes the bottleneck (most likely first) |
| Permission service | Adopting a Zanzibar-style store (SpiceDB/OpenFGA) for `ListObjects` at scale |
| Retrieval service | Reranking requires GPU, or query volume needs independent scaling |
| Model gateway | Multi-provider routing or per-team cost attribution |

---

## 2. The deterministic / LLM boundary

**This is the most important table in the document.** Using an LLM where deterministic code
suffices adds latency, cost, and nondeterminism while removing testability. Getting this
boundary wrong is the most common failure in AI architecture proposals.

| Concern | Implementation | Why |
|---|---|---|
| Permission filtering | **Deterministic SQL** | Correctness is binary and must be testable |
| Temporal validity (`as_of`) | **Deterministic SQL** over time ranges | Date comparison requires no inference |
| Supersession traversal | **Deterministic** recursive CTE | A graph walk, not a judgment |
| Rank fusion (RRF) | **Deterministic** arithmetic | Published formula |
| Lexical retrieval | Postgres FTS | Lexical matching |
| Dense retrieval | pgvector ANN | Similarity, not reasoning |
| Citation linkage | **Deterministic** ID mapping | Must never be hallucinated |
| Audit logging | **Deterministic** middleware | Compliance requirement |
| Retrieval planning | **Rules** | Intent → retriever mix is a lookup, not a decision |
| Contradiction *candidate detection* | **Deterministic** | Same scope + overlapping validity + differing outcome is a SQL query |
| Entity / alias resolution | Dictionary + fuzzy match first; **LLM only on ambiguity** | Cheap path first |
| **Query understanding** | **LLM** | Genuine natural-language ambiguity |
| **Decision extraction** | **LLM** | Requires reading intent from informal prose |
| **Contradiction *assessment*** | **LLM** | Semantic conflict needs judgment |
| **Answer synthesis** | **LLM** | Natural-language generation |
| **Cross-brand generalization** | **LLM + human ratification** | Abstraction requires judgment; stakes require a human |

Note the contradiction pattern specifically: **deterministic code finds candidate pairs; the
LLM only assesses whether a pair genuinely conflicts.** This keeps the expensive,
nondeterministic step on a handful of candidates rather than running it across the corpus.

---

## 3. Retrieval architecture

Diagram: [`diagrams/retrieval-pipeline.mmd`](diagrams/retrieval-pipeline.mmd)

### Why plain vector RAG is insufficient — with evidence, not assertion

**1. Dense retrieval fails on exactly the terms that matter operationally.** BEIR
(NeurIPS 2021), across 18 datasets in strict zero-shot conditions, measured DPR at
**−47.7% relative to BM25**. Only **BM25 + cross-encoder reranking** reached **+11%**. The
paper's companion finding is decisive for Think9: **in-domain performance does not predict
out-of-domain generalization** — and 30 brands means 30 vocabularies of SKUs, campaign
codenames, and supplier names that no public embedding model ever trained on.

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

**3. Vectors have no notion of permission,** and naive post-filtering of ANN results
destroys recall (§3.3).

### The pipeline

```text
Query → QuerySpec (LLM) → permission scope (deterministic)
     → parallel retrieval, each pre-filtered by scope AND time:
          · lexical  (tsvector GIN, text_to_or_tsquery, ts_rank_cd)
          · dense    (pgvector HNSW)
          · structured (direct DecisionRecord lookup)
     → RRF fusion → [optional cross-encoder rerank]
     → graph expansion (recursive CTE: lineage, evidence, related)
     → temporal validation → permission re-check → evidence set → synthesis
```

### 3.1 On calling Postgres FTS "BM25" — we don't

PostgreSQL's `ts_rank` / `ts_rank_cd` have **no IDF, no term-frequency saturation, and no
document-length normalization** — the three properties that define BM25. PostgreSQL's own
documentation states *"it is impossible to produce a fair normalization."* We therefore call
it **cover-density ranking**, not "BM25-style."

The Phase-2 upgrade is **`pg_textsearch`** (TigerData, GA April 2026, PostgreSQL licence,
PG17/18), which provides true BM25 and is already productized by Microsoft in Azure
HorizonDB. **ParadeDB's `pg_search` was evaluated and rejected on licensing — AGPLv3 is an
enterprise non-starter.** Documenting a rejected option with its reason is more useful than
silently omitting it.

### 3.2 Rank fusion, and the k=60 cargo cult

RRF: `score(d) = Σ wᵢ / (k + rankᵢ(d))`.

Its real virtue is **score-scale independence** — BM25 scores and cosine similarities are not
commensurable, so summing them is meaningless. RRF fuses *ranks*, sidestepping normalization
entirely, and is **unsupervised**, which matters when Think9 has zero labelled relevance
judgements on day one.

On the constant: Cormack et al. (2009) wrote that **"k = 60 was fixed during a pilot
investigation and not altered during subsequent validation."** Their own sensitivity table
shows MAP nearly flat from k=10 to k=100, with the actual maximum at **k=80**. So k=60 is a
pilot-study artifact, not a theoretical constant. **We expose `rrf_k` and the per-retriever
weights as tuned configuration**, not hardcoded values — which also gives evaluation a knob.

### 3.3 The filtered-ANN trap

pgvector's documentation is explicit: with an approximate index, filtering is applied
**after** the index scan. *"If a condition matches 10% of rows, with HNSW and default
`hnsw.ef_search` of 40, only 4 rows will match on average."*

For a system where **every** query is filtered by brand and permission, naive post-filtering
would silently return almost nothing. Mitigations, all applied:

1. `hnsw.iterative_scan = relaxed_order` (safe because we rerank downstream)
2. `hnsw.ef_search = 100` at session level
3. B-tree indexes on every metadata column used in a filter
4. Vector index partitioned per brand, so cross-brand leakage requires crossing a physical
   boundary rather than just a predicate

This is the kind of detail that separates a design from a diagram.

---

## 4. Temporal architecture

Diagram: [`diagrams/temporal-memory.mmd`](diagrams/temporal-memory.mmd)

Two independent axes, using Fowler's naming in the UI because *"valid time / transaction
time"* was found to confuse non-engineers:

- **Valid time** (Fowler: *actual time*) — when the decision governs the business. Can be
  backdated or future-dated.
- **Transaction time** (*record time*) — when Think9 believed it. Immutable.

### What Postgres gives us, and what it doesn't

**PostgreSQL 18 added native `WITHOUT OVERLAPS`** for `PRIMARY KEY` and `UNIQUE`, plus
`PERIOD` foreign keys. So *"no two authoritative decisions for the same scope may overlap in
valid time"* is enforced by the **database**, not by application code. This is why the design
targets PG18 specifically.

**Postgres provides nothing for transaction time.** The PG19 development docs state system
time *"can be emulated using triggers or external extensions."* Any proposal claiming
"Postgres does bitemporal out of the box" is wrong. That axis is ours to maintain — via a
`BEFORE UPDATE/DELETE` trigger that rejects mutation outright, fed from an append-only event
log.

### Invariants

1. **Nothing is `UPDATE`d for semantic change.** A revision closes the prior
   `recorded_range` and inserts a new row.
2. **Authoritativeness is derived, never stored.** A decision is authoritative at
   (valid V, recorded R) iff its ranges contain V and R and no `wasRevisionOf` successor is
   itself authoritative at (V, R).
3. **`supersedes` ≠ `amends`.** Supersedes: predecessor becomes non-authoritative. Amends:
   predecessor stays authoritative, refined. A single boolean flag is insufficient — a
   distinction the ADR community learned the hard way.
4. **Supersession must cascade, not merely annotate.** Fowler's warning that "bitemporal
   history alone isn't enough" applies directly: decisions that *cited* an invalidated
   decision must be re-evaluated. This is exactly the seeded Solstice SPF case.

### Vocabulary: we don't invent it

Lineage uses **W3C PROV-O**: `prov:wasRevisionOf` already means "this entity is a revision of
that one." Adopting the standard vocabulary — even in a plain relational schema, without RDF
— gives lineage interoperability and avoids a bespoke ontology nobody else can read.

### Why the model must resolve authority *before* the LLM sees anything

The EMNLP 2024 *Knowledge Conflicts for LLMs* survey establishes that models handle
**inter-context conflict** — two retrieved sources that contradict each other — unreliably.
Retrieving a superseded decision alongside its replacement is textbook inter-context
conflict. **We therefore never hand the model both records and hope it picks correctly.** The
retrieval layer resolves authority deterministically and passes the authoritative record plus
an explicit flag that predecessors exist.

### Why not a graph database

Our traversals are shallow and bounded: authoritative-decision-for-scope, supersession chain
(typically 2–5 hops), decisions-citing-this-evidence. Recursive CTEs over an indexed edge
table handle these comfortably. A dedicated graph DB buys index-free adjacency for deep
traversal we do not perform, at the cost of a second datastore with its own consistency,
backup, and — critically — its own temporal semantics.

**We also declined Graphiti**, despite it being the closest off-the-shelf match for the
temporal layer, because it backs onto Neo4j / FalkorDB / Neptune and **not Postgres**.
Adopting it would split the source of truth across two consistency domains and forfeit PG18's
`WITHOUT OVERLAPS` — the mechanism that makes temporal integrity a database guarantee. Its
four-timestamp edge model remains our design template. Revisit only on evidence: p95
traversal depth beyond ~6 hops, or cross-brand similarity traversal becoming a primary
workload.

---

## 5. Agent architecture

Diagram: [`diagrams/agent-orchestration.mmd`](diagrams/agent-orchestration.mmd)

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

Separate **write-path** agents (Ingestion, Decision Extraction, Generalization) run
asynchronously and always terminate at a human ratification queue.

### Why a state machine and not a framework

Anthropic's own guidance distinguishes **workflows** ("LLMs and tools orchestrated through
predefined code paths") from **agents** ("LLMs dynamically direct their own processes"), and
advises adding complexity "only when it demonstrably improves outcomes." Think9 Brain's query
path is a fixed DAG with one conditional branch. That is a workflow.

We evaluated **LangGraph (1.2.10)** and declined it for the MVP:

- It pulls `langchain-core<2` plus four `langgraph-*` packages — a large, fast-moving
  dependency surface for a system whose orchestration is ~200 lines.
- Its headline value is checkpointing. **We already run PostgreSQL**, and a `runs` +
  `run_steps` table gives durable state that is additionally *queryable* for audit and
  OpenTelemetry correlation — which opaque checkpoint blobs are not.
- Its Postgres checkpointer requires psycopg3, which would constrain our driver choice.
- Its `interrupt()` **re-runs the node from the top on resume**, so any pre-interrupt side
  effect must be idempotent — a real foot-gun for nodes that write or call an LLM.

**Mitigation that keeps the door open:** nodes are written with a LangGraph-shaped contract —
`async def node(state: State) -> dict` returning a partial-state patch, plus a pure router
function per branch point. Migration later is mechanical. This converts *"we didn't use the
framework"* into *"we deliberately kept the framework optional."* We would reverse the
decision if cyclical planner/executor agents or cross-process pause/resume enter scope.

### On multi-agent decomposition — the honest reading

Anthropic reports a multi-agent research system outperforming single-agent by **90.2%** on an
internal eval — but also that multi-agent uses **~15× the tokens of chat**, and that **token
usage alone explains 80% of performance variance** on BrowseComp. Much of the "multi-agent
advantage" is buying more inference. Meanwhile Cognition's *Don't Build Multi-Agents* argues
from production experience that dispersed decision-making without shared context produces
conflicting implicit decisions.

The two are reconcilable once the axis is visible: **Anthropic's win case is read-only,
parallel, low-dependency research; Cognition's failure case is write-heavy, high-dependency
construction.** Our design rule follows directly:

> **Parallelize retrieval and per-source analysis. Serialize synthesis through a single agent
> holding full context.**

Routine single-brand queries must never pay 15×.

---

## 6. Security architecture

Diagram: [`diagrams/security.mmd`](diagrams/security.mmd). Full treatment in
`11-risks-and-guardrails.md`.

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

Three details that carry most of the weight:

**Chunking silently drops ACLs.** Microsoft documents this explicitly for Azure AI Search —
if a skillset chunks documents, ACL fields must be moved to index projections or chunk-level
references are not filtered. Embeddings inherit no permissions on their own. **This is where
most home-grown RAG systems leak.**

**Pre-filter, never post-filter.** Post-trimming after top-k both leaks information via result
counts and destroys recall (§3.3). Azure's own docs warn that a security filter is *"just a
string used in a filter expression"* — a convention, not a boundary. Filters are injected
server-side; the client never supplies them.

**Re-check at assembly answers Zanzibar's "new enemy" problem.** An employee moves from Brand
A to Brand B and is removed from a channel; a naive index still serves them content posted
afterwards. A permission-version staleness SLO with re-check on assembly closes this.

### Prompt injection: the honest position

Think9 Brain has, by construction, two legs of Willison's **lethal trifecta** — private data
access and untrusted-content exposure. Every Slack message and transcript across 30 brands,
including anything touched by contractors or shared channels, is attacker-authorable text
that will enter a context window. **Therefore our posture reduces largely to controlling the
third leg: egress.**

The Slack AI case (PromptArmor, 2024) is directly on point because we ingest Slack: an
attacker posts injection text in a public channel they alone inhabit, it is retrieved into
the same context as the victim's private data, and the model is induced to render a link
carrying secrets. **Slack rejected the report, calling the retrieval scope "intended
behavior."** The risk cannot be outsourced to the platform.

Controls that work:
- Synthesis node has **no tool access and no network egress**; egress allowlist as a
  capability grant
- **No auto-rendered markdown images or external links** — closes the documented
  exfiltration channel; strict CSP
- **LLM Map-Reduce** — one sandboxed sub-agent per document with constrained structured
  output, so a poisoned document is contained
- **Plan-Then-Execute** — the plan is fixed before untrusted data is seen

What does **not** work, stated openly: injection-detection classifiers as a primary control.
Willison: *"95% is very much a failing grade."* Anthropic's own data shows ~0.1% attack
success single-attempt rising to **5–6% after 100 adaptive attempts**, with the explicit
conclusion that model-layer protection *"can't stand alone."* CaMeL demonstrates provable
resistance at a measured cost of **~7 points of task success (77% vs 84% on AgentDojo)**.

**We limit blast radius. We do not claim immunity.**

---

## 7. Platform services

| Service | Role | Note |
|---|---|---|
| **Permission Service** | Resolves accessible-object set; `ListObjects`-style reverse query | Phase 2: SpiceDB/OpenFGA |
| **Model Gateway** | Provider abstraction; model ID is one config value | Handles `stop_reason: "refusal"` explicitly |
| **Audit Log** | Immutable: identity, query, scope applied, records touched, response hash | Designed for a DPDP audit from day one |
| **Observability** | OTel auto-instrumentation for HTTP/DB; manual `gen_ai.*` spans | GenAI semconv is at **"Development" status** — we emit the attributes behind one helper and do **not** claim standards compliance |
| **Eval Harness** | Regression gate in CI | **Permission leakage hard-fails the build** |
| **Feedback Loop** | Ratification accept/edit/reject captured as extraction training signal | The edit *diff* is the highest-value signal |

---

## 8. What we deliberately did not build

| Not built | Why |
|---|---|
| Knowledge graph / GraphRAG | GraphRAG-Bench (independent): *"GraphRAG frequently underperforms vanilla RAG on many real-world tasks."* Microsoft's own LazyGraphRAG reports indexing at **0.1% of full GraphRAG's cost**, effectively conceding eager graph indexing was indefensible. Revisit only for global sensemaking. |
| Dedicated graph database | Shallow traversals; recursive CTEs suffice (§4) |
| Graphiti | No Postgres backend; splits source of truth (§4) |
| LangGraph | Dependency cost without capability for a fixed 8-node DAG (§5) |
| Microservices | No proven users yet (§1) |
| Fine-tuned models | No training data until the ratification loop has run |
| Cross-encoder reranking **on by default** | Real latency cost; ships flag-gated, top-20 only |
| Real connectors in the prototype | The prototype proves the reasoning layer, not integration plumbing |

---

**Next:** [`04-workflows.md`](04-workflows.md) — the eight workflows, traced end to end.
