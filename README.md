# Decision-Readiness-Institutional-Velocity-Engine- Prototype

A working demonstration of decision reconstruction, cross-brand precedent transfer,
bitemporal validity reasoning, and permission-aware retrieval.

**All data is synthetic.** Every brand, person, supplier, and event was invented for
this prototype. No real or confidential organizational information is represented.

## 🎥 Project Demo

[Watch the Project Demo and other documentation](https://drive.google.com/drive/folders/1f3_ZF8ZLSq4YSE-jBYRcbO92ukYjbOAI?usp=drive_link)
---

## What this proves, and what it doesn't

This is deliberately **the smallest compelling demonstration**, not a miniature of the
whole system.

| Proven here, with tests | Not attempted |
|---|---|
| Bitemporal resolution — "what was true then" vs "what is authoritative now" | Real Slack/Drive/Notion connectors |
| Supersession lineage and cascade detection | SSO / production auth |
| Permission enforcement in the query predicate, with negative controls | Multi-tenancy at 30-brand scale |
| Hybrid retrieval (lexical + dense) fused by RRF | Cross-encoder reranking (shipped off by default) |
| Contradiction detection: deterministic candidates, judged separately | Model fine-tuning |
| Abstention as a first-class outcome | Horizontal scale |
| Citation-grounded answers | The full agent set |

---

## Quick start — no Docker, no API key, no model download

This is the path that produced the test output in the submission.

```bash
pip install -r requirements.txt      # fastapi, uvicorn, pytest, httpx
```

**Run the demo:**

```bash
python scripts/demo.py               # all five scenarios
python scripts/demo.py 3             # just the temporal-validity one
python scripts/demo.py 3 --trace     # include the agent trace
```

**Run the tests:**

```bash
python -m pytest tests -q
```

**Run the evaluation harness:**

```bash
python eval/run_eval.py              # human-readable
python eval/run_eval.py --json       # for CI
```

**Start the web UI:**

```bash
uvicorn app.main:app --app-dir backend --reload
# open http://localhost:8000
```

Everything above runs offline and deterministically. `LLM_MODE` defaults to `mock`,
which assembles answers from retrieved evidence only — it has no generative capacity,
so it cannot fabricate. That is what makes the test suite reproducible.

---

## Verified output

Run on Windows 11, Python 3.12.10, at the time of submission:

```
$ python -m pytest tests -q
119 passed, 27 skipped in 2.38s     # no database: the Postgres tests skip, with a reason
146 passed in 4.14s                 # with PostgreSQL 18 running

$ python eval/run_eval.py
  Cases            20/20 passed (100%)
  Latency p50      1.7 ms      (range across runs: 1.5 - 3.9)
  Latency p95      4.6 ms      (range across runs: 2.1 - 8.5)

  BY CATEGORY
    [ok ] abstention               2/2
    [ok ] contradiction            2/2
    [ok ] cross_brand_precedent    3/3
    [ok ] decision_reconstruction  4/4
    [ok ] outcome_lookup           1/1
    [ok ] permission               3/3
    [ok ] permission_control       1/1
    [ok ] temporal_validity        4/4

  HARD GATES
    permission leakage    0  (target: 0 — build-failing)
    hard-gate failures    0

  VERDICT: PASS
```

Latency figures are for the in-memory store in deterministic mode. They are **not** a
prediction of production latency, which will be dominated by LLM round-trips measured
in seconds. They are reported because they are what was measured, not as a claim about
the real system — and reported with their spread because repeated runs on the same
machine varied by roughly 3-4×. Expect your own numbers to differ; the case results and
the hard gates, unlike the timings, are deterministic and will reproduce exactly.

---

## With Docker (PostgreSQL 18 + pgvector) — EXECUTED AND VERIFIED

Run against **PostgreSQL 18.4 (Debian 18.4-1.pgdg13+1) + pgvector 0.8.6**.

```bash
cp .env.example .env             # set POSTGRES_PASSWORD
docker compose up -d db          # waits on healthcheck
python scripts/seed_pg.py        # load the synthetic corpus
python scripts/verify_pg.py      # end-to-end verification
python scripts/verify_parity.py  # memory vs postgres, field by field
docker exec -i prototype-db-1 psql -U think9 -d think9 -f - < db/verify_constraints.sql
```

### Serving the API from Postgres

`PostgresStore` implements the same `Store` protocol and is selected by config:

```bash
STORE_BACKEND=postgres DATABASE_URL=postgresql://think9:...@localhost:5433/think9 \
  uvicorn app.main:app --app-dir backend
```

`/api/health` reports which backend is live:

```json
{"status":"ok","store_backend":"PostgresStore","evidence_units":36,"decisions":8}
```

Selection is deliberately **fail-loud**. `get_store()` raises when
`STORE_BACKEND=postgres` and the database is unreachable rather than falling back to
memory: the two backends behave identically and secure data differently, so a silent
downgrade would be invisible in exactly the situation where it matters most. A test
asserts the exception.

> **Port note:** the compose file maps host port `${POSTGRES_PORT:-5432}`. If you already
> run PostgreSQL natively on Windows, the host service wins the bind and every TCP
> connection silently reaches *that* server instead — the symptom is
> `password authentication failed for user "think9"` while `psql` **inside** the
> container works fine. Set `POSTGRES_PORT=5433` in `.env`.

### The schema constraint, actually enforced

```sql
CONSTRAINT decision_no_valid_overlap
    EXCLUDE USING GIST (scope_key WITH =, valid_range WITH &&, recorded_range WITH &&)
    WHERE (status = 'active')
```

Attempting an overlapping decision for the same scope:

```
ERROR: conflicting key value violates exclusion constraint "decision_no_valid_overlap"
```

"No two authoritative decisions for the same scope may overlap in valid time" is a
**database guarantee**, not application logic — demonstrated, not asserted.

### Constraint suite — 10/10

| Test | Expected | Result |
|---|---|---|
| Overlapping `valid_range`, same scope | REJECTED | ✅ exclusion constraint |
| Adjacent range `[)`, no overlap | ACCEPTED | ✅ |
| Semantic `UPDATE` (rewrite rationale) | REJECTED | ✅ *"Decision records are immutable"* |
| `DELETE` a decision | REJECTED | ✅ *"append-only and are never deleted"* |
| `status`/`outcome` UPDATE | ALLOWED | ✅ |
| Empty ACL array | REJECTED | ✅ fail closed |
| `DELETE` from `audit_log` | REJECTED | ✅ |
| pgvector cosine, orthogonal vectors | 1.0000 | ✅ |
| Recursive supersession chain | `test_001 → test_003` | ✅ |
| `hybrid_search()` callable | yes | ✅ |

### End-to-end — `scripts/verify_pg.py`

```
1. HYBRID RETRIEVAL (tsvector + pgvector, RRF fused in SQL)
     doc_001  score=0.016393     doc_002  score=0.016129
   [ok] top result is the supplier-escalation document

2. PERMISSION PREDICATE RUNS INSIDE THE SQL
     Dev Sharma  sees: [doc_003 doc_004 doc_005 doc_006 doc_007 doc_008]
     Vikram Nair sees: [doc_003 doc_004 doc_005 doc_006 doc_007 doc_008 doc_009]
   [ok] doc_009 INVISIBLE to unauthorised scope
   [ok] NEGATIVE CONTROL: doc_009 VISIBLE to leadership

4. BITEMPORAL AS-OF RESOLUTION
   [ok] supplier as-of March 2025 -> dec_001
   [ok] supplier as-of today      -> dec_002

5. SUPERSESSION CHAIN VIA RECURSIVE CTE
   [ok] dec_001 -> dec_002        [ok] dec_003 -> dec_004

6. STALE-BASIS DETECTION (the SPF case) — pure SQL
     dec_005 rests on dec_003, superseded by dec_004
   [ok] does NOT flag dec_007, which cites a still-authoritative record

7. [ok] HNSW index exists on evidence_unit.embedding

VERDICT: PASS — all checks passed against real PostgreSQL 18
```

---

## With a real model — wired, but not yet invoked

```bash
export ANTHROPIC_API_KEY=sk-ant-...
export LLM_MODE=claude
python scripts/demo.py
```

**Be clear about what this currently does: almost nothing.** `ClaudeProvider` is
implemented and correct — current model IDs, `thinking={"type":"adaptive"}`, `refusal`
handling, prompt-cache breakpoint — but **`llm.complete()` is not called anywhere in the
agent pipeline.** The only place the provider is read is a log line recording its name.

That is not an oversight in the two places it matters most:

- **Decision cards need no generation.** `decision`, `rationale`, `alternatives[].why_rejected`
  are already structured fields. Rendering them deterministically means zero hallucination
  surface and byte-identical output across runs — strictly better than paraphrasing them
  through a model.
- **Query understanding is regex in mock mode** so the test suite and evaluation harness are
  reproducible.

Where a real model **would** earn its place, and what remains to be built:

| Node | Now | With Claude |
|---|---|---|
| Query Understanding | Regex rules | Genuine NL parsing — the *"Has another **Think9** brand…"* misclassification (bug 2) is exactly the class of error regex produces and an LLM would not |
| Decision Extraction | Not built — records are pre-ratified fixtures | Mining decisions out of raw meeting notes. **This is the single biggest unbuilt piece** |
| Synthesis narration | Deterministic card render | A short plain-English summary above the cards |
| Contradiction assessment | Deterministic detection only | Judging whether a detected pair genuinely conflicts |

So the honest summary: the **provider abstraction** is proven, the **deterministic core** is
proven, and the **LLM-dependent nodes are specified but not implemented**. Setting a key
today changes the reported `llm_mode` and nothing else.

---

## Layout

```
.
├── backend/app/
│   ├── temporal.py           bitemporal reasoning — pure functions, no I/O
│   ├── store.py              Store protocol; InMemoryStore implementation
│   ├── main.py               FastAPI: JSON API + server-rendered UI
│   ├── agents/graph.py       the 8-node state machine
│   ├── retrieval/
│   │   ├── fusion.py         RRF + BM25 + cosine
│   │   └── embeddings.py     hashing (default) / local / voyage
│   ├── security/permissions.py   fail-closed ACL logic
│   └── llm/gateway.py        mock (default) / claude
├── data/
│   ├── corpus/               11 synthetic source documents
│   ├── decisions.json        8 ratified decision records + 2 learnings
│   └── seed.json             brands, people, groups, personas
├── eval/
│   ├── golden.json           20-case golden set
│   └── run_eval.py           harness; non-zero exit on any hard-gate failure
├── tests/                    146 tests (27 Postgres-backed, skipped when absent)
├── db/init/01-schema.sql     PostgreSQL 18 schema (production path)
├── frontend/static/          UI — no build step
├── scripts/                  demo.py, seed_pg.py, verify_pg.py, verify_parity.py
├── Workflow_Diagrams/        9 Mermaid diagrams (architecture, retrieval, agent, etc.)
├── Docs/                     17 design documents (problem, architecture, workflows, etc.)
├── docker-compose.yml        PostgreSQL 18 + pgvector
├── Dockerfile                API container
├── requirements.txt          pinned dependencies
└── .env.example              environment template
```

**Why the deterministic core is pure functions with no I/O:** permission filtering,
temporal resolution, and rank fusion are the properties that must be *provably* correct.
Keeping them free of database and network dependencies means they are exhaustively
testable in milliseconds, and the same logic runs unchanged against either store.

---

## Documentation Index

### Workflow Diagrams (`Workflow_Diagrams/`)
All system diagrams are in Mermaid format (`.mmd`) and render in GitHub, VS Code, or mermaid.live:

| Diagram | Description |
|---|---|
| [`architecture.mmd`](Workflow_Diagrams/architecture.mmd) | Full system — 8 layers in a modular monolith |
| [`data-ingestion.mmd`](Workflow_Diagrams/data-ingestion.mmd) | Write path: ingestion → extraction → human ratification |
| [`agent-orchestration.mmd`](Workflow_Diagrams/agent-orchestration.mmd) | 8-node query state machine |
| [`retrieval-pipeline.mmd`](Workflow_Diagrams/retrieval-pipeline.mmd) | Hybrid retrieval with permission/temporal pre-filtering |
| [`decision-memory.mmd`](Workflow_Diagrams/decision-memory.mmd) | Data model: decisions, evidence, lineage, assumptions |
| [`temporal-memory.mmd`](Workflow_Diagrams/temporal-memory.mmd) | Bitemporal reasoning (valid time / transaction time) |
| [`cross-brand-learning.mmd`](Workflow_Diagrams/cross-brand-learning.mmd) | Abstraction boundary & context-difference panel |
| [`human-in-loop.mmd`](Workflow_Diagrams/human-in-loop.mmd) | Where human gates are mandatory (by consequence, not capability) |
| [`security.mmd`](Workflow_Diagrams/security.mmd) | Permission propagation & prompt injection threat model |
| [`deployment.mmd`](Workflow_Diagrams/deployment.mmd) | Deployment topology & service extraction triggers |

### Design Documents (`Docs/`)
Sequential reading order for the full proposal:

| Document | Topic |
|---|---|
| [`01-problem-and-opportunity.md`](Docs/01-problem-and-opportunity.md) | Why 30 brands breaks coordination, and the context-reconstruction bottleneck |
| [`02-think9-brain.md`](Docs/02-think9-brain.md) | What the system is, who uses it, what it must never do |
| [`03-system-architecture.md`](Docs/03-system-architecture.md) | Eight layers, deterministic/LLM boundary, retrieval, temporal, agent architecture |
| [`04-workflows.md`](Docs/04-workflows.md) | Eight workflows traced end-to-end with seeded data |
| [`05-architecture-diagrams.md`](Docs/05-architecture-diagrams.md) | Guide to all 10 diagrams: what each argues and what to look at |
| [`06-tech-stack.md`](Docs/06-tech-stack.md) | Every technology choice with rejected alternatives |
| [`07-evaluation.md`](Docs/07-evaluation.md) | Evaluation harness, golden set, hard gates |
| [`08-30-day-roadmap.md`](Docs/08-30-day-roadmap.md) | Phase-gated execution plan |
| [`09-execution-plan.md`](Docs/09-execution-plan.md) | Detailed task breakdown |
| [`10-business-impact.md`](Docs/10-business-impact.md) | Measurement model & baseline protocol (no invented percentages) |
| [`11-risks-and-guardrails.md`](Docs/11-risks-and-guardrails.md) | Security, privacy, operational risks with mitigations |
| [`12-product-experience.md`](Docs/12-product-experience.md) | Decision card UI, review queue, onboarding |
| [`13-demo-script.md`](Docs/13-demo-script.md) | Scripted walkthrough for the five demo scenarios |
| [`14-video-walkthrough.md`](Docs/14-video-walkthrough.md) | Video recording plan |
| [`15-executive-summary.md`](Docs/15-executive-summary.md) | One-page summary for leadership |
| [`16-slide-deck-outline.md`](Docs/16-slide-deck-outline.md) | Presentation structure |
| [`FINAL-REPORT.md`](Docs/FINAL-REPORT.md) | Consolidated submission document |
| [`FINAL-CHECKLIST.md`](Docs/FINAL-CHECKLIST.md) | Submission readiness checklist |
| [`ARCHITECTURE.md`](Docs/ARCHITECTURE.md) | Technical architecture summary |

---

## The seeded scenarios

The corpus is deliberately constructed to contain four structures:

1. **A supersession chain.** Vanya contracts Meridian Botanicals (Nov 2024) on unit cost;
   the recorded assumption "lead time holds near 21 days" fails as delivered lead time
   reaches 45 days, causing a 12-day stockout and a deferred launch; Kaveri Naturals
   replaces them (Oct 2025).
2. **A cross-brand learning.** Vanya's hero-SKU launch (2025) generalizes to `gl_001`
   with `evidence_strength: low`, `n=1`, and an explicit record of **what did not
   transfer**. Brewhaus is about to make the same call in Oct 2026.
3. **A contradiction.** The Solstice SPF claim (Jan 2026) rests on claims standard v1,
   which was superseded seven months earlier by v2 — under which there is no
   ingredient-level route for an SPF number.
4. **A restricted record.** A leadership-only margin-floor document used to prove
   permission enforcement, with a **negative control** confirming leadership *can* see it
   (otherwise the exclusion tests would pass vacuously).

---

## Thirteen bugs, and where each was caught

Recorded because a prototype where nothing went wrong usually means nothing was checked.
The grouping matters more than the count: **each layer of verification caught a class of
bug the previous layer was structurally unable to see.**

**Found by the test suite (3):**

1. **Abstention was unreachable.** The stoplist omitted interrogatives, so "What is our
   policy on X?" matched documents on the token *"what"* — meaning the system could
   always find "evidence" and would never abstain. Fixed by stopping interrogatives and
   replacing the count-based floor with a corpus-vocabulary test.
2. **Cross-brand intent silently misclassified.** The pattern required the literal phrase
   "another brand", so *"Has another **Think9** brand run this?"* fell through to
   `general`. It only passed initially because learnings were attached unconditionally —
   which masked the bug.
3. **Permission is not relevance.** Every readable learning was attached to every answer,
   putting a launch-strategy pattern inside a legal-validity response. Now gated on
   intent plus term overlap.

**Found only by actually running PostgreSQL (3):**

4. **PG18 changed the Docker data-directory convention.** The compose volume used the
   PG17-era `/var/lib/postgresql/data`. PostgreSQL 18+ requires the mount at
   `/var/lib/postgresql` (data lives in a major-version subdirectory so `pg_upgrade
   --link` works without crossing a mount boundary). The container exit(1)s otherwise.
   This would have shipped as broken config.
5. **A trigger that worked by accident.** `reject_delete()` referenced
   `OLD.decision_id`, so on `audit_log` — which has no such column — the DELETE was
   blocked by a *"record old has no field"* runtime error rather than by the intended
   guard. Correct outcome, wrong mechanism, and fragile. Now table-agnostic via
   `TG_TABLE_NAME`.
6. **The two backends had diverged.** The `dec_005 → dec_003` citation was a hardcoded
   special case in Python, so the Postgres path never received the lineage edge and
   silently failed to detect the SPF contradiction. Citations are now data-driven in
   `decisions.json`, and both backends see identical lineage.

Bug 6 also exposed a bad test of my own: the stale-basis check asserted `len(stale) >= 0`,
which can never fail. It now asserts the specific expected finding **and** that a valid
citation is *not* flagged.

**Found only by a human clicking through the UI (6):**

The API test suite was green throughout all of these. It could not have caught them,
because it asserts on JSON and these are failures of *relevance* and *presentation*.

7. **Presence in the result set was treated as relevance.** Decisions were anchored to
   *every* retrieved document. Hybrid retrieval always returns something — BM25 and dense
   both produce a ranked list however weak the match — so any in-scope decision became
   "relevant". Now anchored to the **top-6 ranked** evidence only.
8. **The contradiction alert fired on the wrong subject.** It triggered when the *cited
   policy* appeared in results, not the decision resting on it. Legal-standard wording is
   textually close to many queries, so the same SPF contradiction surfaced on questions
   about margin floors and launch planning. **An alert that appears on every query trains
   users to ignore it — worse than not having one.**
9. **A hard domain filter hid the very thing the system exists to surface.** *"Is the SPF
   **claim** valid?"* infers `domain=legal`, but the decision at issue is a *marketing*
   decision resting on a legal policy — so it was filtered out. Retrieval evidence now
   outranks a regex-inferred domain.
10. **Abstention shipped a payload.** `"I don't have enough evidence"` arrived alongside
    decision records. The UI never rendered them, but the API is a contract too.
11. **A demo chip silently reassigned the identity.** Selecting a persona and then clicking
    a chip switched the persona without saying so — making a correctly-working permission
    model look broken. The chip now highlights the change and states it.
12. **The result never showed who asked.** Two permission-scoped answers looked identical
    on screen, so there was no way to confirm which identity produced them. Every result now
    carries an `ASKED BY` badge and a decision count.

**The lesson worth taking from bugs 7–12:** automated tests only catch what you thought to
assert. All six were live while 117 tests and 20/20 evaluation cases reported green — the
backend was correct and the interface was telling a false story. For a system whose entire
value proposition is trustworthiness, a correct answer presented misleadingly is not a
smaller failure than a wrong answer.

**Found only by making the two backends compare themselves (1):**

13. **Hybrid search on Postgres was not hybrid.** `hybrid_search()` built its lexical
    query with `websearch_to_tsquery`, which joins terms with **AND**. The question
    *"Why did we stop using Meridian Botanicals?"* became
    `'stop' & 'use' & 'meridian' & 'botan'`, requiring all four lexemes inside one
    chunk — and matched **0 of 36 chunks**. The lexical retriever contributed nothing,
    so the production path silently degraded to dense-only retrieval: precisely the
    failure `03-system-architecture.md` argues against, shipped inside the function
    written to prevent it. Fixed with a `text_to_or_tsquery()` helper that goes through
    `to_tsvector` first (inheriting stemming and the stopword list) and ORs the lexemes,
    leaving `ts_rank_cd` to do the ranking. Matches went 0 → 18 of 36.

    **Why nothing caught it earlier.** `verify_pg.py` asserted only that `doc_002`
    appeared in the top 3 — which dense retrieval alone satisfies. The check passed
    while half the retrieval stack was dead. It took `verify_parity.py`, which runs the
    same questions through both backends and compares, to expose it: the fused scores
    on Postgres were exactly `1/61`, `1/62`, `1/63`…, the signature of a single
    contributing list. A regression test now asserts the lexical half matches something.

Each bug has a regression test or a verification check.

---

## Known limitations

- **No LLM call happens in the agent pipeline at all.** `llm.complete()` is never invoked;
  the provider abstraction is proven, the model-dependent nodes are not. Query
  understanding is regex, and decision cards are rendered deterministically from
  structured fields. Answer *correctness* and *grounding* are demonstrated here; answer
  *fluency* and *extraction from raw text* are not.
- **Decision extraction is not implemented.** The prototype ships pre-ratified decision
  records as fixtures. Turning raw meeting notes into candidate records — the write path
  in `Workflow_Diagrams/data-ingestion.mmd` — is specified but unbuilt, and it is the piece whose
  precision determines whether the whole system is trustworthy.
- The hashing embedder is not a semantic model. It gives the dense channel real,
  reproducible behaviour distinct from lexical, but it does not demonstrate semantic
  retrieval quality. Use `EMBEDDING_MODE=local` for that.
- Ingestion reads a fixed corpus format. Production would use Unstructured (Apache-2.0)
  rather than the fixture parser here.
- Cross-encoder reranking is implemented as a config flag but not benchmarked; the only
  published throughput figures for the candidate model are GPU-only and not transferable.
- The Postgres path is verified for **schema, constraints, retrieval, permissions,
  temporal resolution and lineage**. The FastAPI app still runs against the in-memory
  store by default — a `PostgresStore` implementing the same `Store` protocol is the
  remaining wiring, and `scripts/verify_pg.py` already exercises every query it would
  issue.
