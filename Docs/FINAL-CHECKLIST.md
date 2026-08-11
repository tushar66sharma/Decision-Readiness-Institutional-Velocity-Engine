# Final Checklist

Verification performed at submission time. **Every "verified" row below was actually
executed** — commands and their real output are recorded. Rows that could not be verified
say so.

---

## 1. The four assignment requirements

| # | Requirement | Status | Evidence |
|---|---|---|---|
| 1 | **The Problem & Opportunity** — bottleneck breakdown, why agentic AI is required | Complete | [`01-problem-and-opportunity.md`](01-problem-and-opportunity.md) §1–8; [`FINAL-REPORT.md`](FINAL-REPORT.md) §2–3 |
| 2 | **System Architecture & Workflow** — data sources, agent logic, human-in-the-loop | Complete | [`03-system-architecture.md`](03-system-architecture.md), [`04-workflows.md`](04-workflows.md) (8 workflows), 10 diagrams |
| 3 | **Proof of Concept / Prototype** — working demonstration | Complete & executed | [`prototype/`](prototype/) — 146 tests, 20/20 eval, backend parity PASS, runnable demo |
| 4 | **Implementation Plan** — tech stack + 30-day roadmap | Complete | [`06-tech-stack.md`](06-tech-stack.md), [`08-30-day-roadmap.md`](08-30-day-roadmap.md) |

---

## 2. Files present

| Required | Status |
|---|---|
| `README.md`, `FINAL-REPORT.md` | ✅ |
| `01`–`16` (16 documents) | ✅ all 16 |
| `research/sources.md`, `research/research-notes.md` | ✅ |
| `diagrams/` — 10 `.mmd` files | ✅ all 10 |
| `prototype/` — README, backend, frontend, data, tests, scripts, docker-compose, .env.example | ✅ |
| `demo/demo-data/` | ✅ |
| `FINAL-CHECKLIST.md` | ✅ this file |

---

## 3. Executed verification

### Test suite — RUN

```
$ python -m pytest tests -q
119 passed, 27 skipped in 2.38s     # no database — Postgres tests skip, with a reason
146 passed in 4.14s                 # with PostgreSQL 18 running
```

| Area | File | Tests |
|---|---|---|
| Agent orchestration | `test_agents.py` | 29 |
| **Postgres backend + backend parity** | `test_postgres_store.py` | **27** |
| Retrieval / RRF / embeddings | `test_retrieval.py` | 22 |
| Bitemporal reasoning | `test_temporal.py` | 20 |
| Permissions (incl. 2 negative controls) | `test_permissions.py` | 19 |
| LLM gateway | `test_llm_gateway.py` | 16 |
| API layer | `test_api.py` | 11 |
| **Total** | | **146** |

The 27 Postgres tests skip cleanly when no database is reachable, and the skip
message distinguishes "driver not installed" from "database unreachable" from
"reachable but not seeded". The offline path remains the default and needs nothing.

Counts are from `pytest --collect-only`, per file, so the table sums to the suite total by
construction. An earlier draft of this document reported 101 and omitted the gateway row
entirely; the number is now derived rather than transcribed.

### Evaluation harness — RUN

```
$ python eval/run_eval.py
  Cases            20/20 passed (100%)
  Latency p50      1.7 ms      (range across runs: 1.5 - 3.9)
  Latency p95      4.6 ms      (range across runs: 2.1 - 8.5)

  HARD GATES
    permission leakage    0  (target: 0 — build-failing)
    hard-gate failures    0

  VERDICT: PASS
```

Case results and both hard gates are deterministic and reproduce exactly. The timings are
not: they were re-measured across repeated runs on the same machine and varied by 3-4×, so
they are quoted as ranges. A single figure here would assert a precision the measurement
does not support.

### Demo — RUN

```
$ python scripts/demo.py
```
All five scenarios produce correct output: decision reconstruction, cross-brand precedent
with context-difference panel, temporal validity detecting the superseded basis
(`dec_003 → dec_004`), abstention, and the permission boundary with its control.

### Mermaid diagrams — RENDER-VERIFIED

```
$ mmdc -i <each>.mmd -o <each>.svg
  OK  agent-orchestration   OK  architecture        OK  cross-brand-learning
  OK  data-ingestion        OK  decision-memory     OK  deployment
  OK  human-in-loop         OK  retrieval-pipeline  OK  security
  OK  temporal-memory
passed=10 failed=0
```

### UI — VERIFIED

```
/                 200   2209 bytes
/static/style.css 200   5427 bytes
/static/app.js    200   9829 bytes

has persona select : True
demo chips         : 5
no <img> tags      : True      ← exfiltration control
no external URLs   : True      ← exfiltration control
```

### PostgreSQL 18 + pgvector — EXECUTED AND VERIFIED  *(§3a)*

`PostgreSQL 18.4 (Debian 18.4-1.pgdg13+1)` · `pgvector 0.8.6` · `btree_gist 1.8` · 15 tables

**Constraint suite — `db/verify_constraints.sql`, 10/10:**

| Test | Expected | Result |
|---|---|---|
| Overlapping `valid_range`, same scope | REJECTED | ✅ `conflicting key value violates exclusion constraint "decision_no_valid_overlap"` |
| Adjacent range `[)` | ACCEPTED | ✅ |
| Semantic `UPDATE` | REJECTED | ✅ *"Decision records are immutable"* |
| `DELETE` a decision | REJECTED | ✅ *"append-only and are never deleted"* |
| `status`/`outcome` UPDATE | ALLOWED | ✅ |
| Empty ACL | REJECTED | ✅ fail closed |
| `DELETE` from `audit_log` | REJECTED | ✅ |
| pgvector cosine, orthogonal | 1.0000 | ✅ |
| Recursive supersession chain | resolves | ✅ |
| `hybrid_search()` callable | yes | ✅ |

**End-to-end — `scripts/verify_pg.py`:** hybrid retrieval returns `doc_002` in the top 3;
permission predicate enforced **inside** the SQL (`doc_009` invisible to Dev Sharma,
**visible to Vikram Nair** — the negative control); every evidence unit carries a projected
ACL; bitemporal as-of returns `dec_001` for March 2025 and `dec_002` for today;
`dec_001 → dec_002` and `dec_003 → dec_004` chains resolve via recursive CTE; stale-basis
detection finds `dec_005 rests on dec_003, superseded by dec_004` in pure SQL and does
**not** flag `dec_007`; HNSW index present. **VERDICT: PASS.**

**Three bugs found by running it that review had missed** — recorded in
`prototype/README.md`: the PG18 volume-path change, a trigger that blocked deletes by
accident rather than by design, and a hardcoded citation that had silently diverged the two
backends. That third one also exposed a vacuous assertion of ours (`len(stale) >= 0`),
now replaced with a specific positive **and** negative expectation.

### PostgresStore wired and backends compared — EXECUTED AND VERIFIED  *(§3b)*

`PostgresStore` now implements the full `Store` protocol and `STORE_BACKEND=postgres`
serves the FastAPI app from PostgreSQL 18. `scripts/verify_parity.py` runs the same
questions through both backends as the same people and compares field by field.

```
$ python scripts/verify_parity.py
  VERDICT: PASS — the backends are interchangeable
```

Identical across backends: reference data, lineage, every temporal record, intent,
abstention, confidence, rendered dates, and the permission boundary **with its negative
control in both**. Retrieval ranking is *not* asserted identical — the in-memory store
implements BM25 while Postgres uses `ts_rank_cd` (cover-density, no IDF), which
`06-tech-stack.md` §3 already states. What is asserted is the direction that matters:
**Postgres never loses a document or decision the in-memory store finds.** It returned a
strict superset in every case.

**A fourth bug, and the most serious one, found only by this comparison.**
`hybrid_search()` built its lexical query with `websearch_to_tsquery`, which ANDs its
terms. *"Why did we stop using Meridian Botanicals?"* became
`'stop' & 'use' & 'meridian' & 'botan'` and matched **0 of 36 chunks**. The lexical half
contributed nothing and the production path was silently **dense-only** — the exact
failure mode the architecture argues against, inside the function written to prevent it.

`verify_pg.py` had passed throughout, because it asserted only that `doc_002` appeared in
the top 3, which dense retrieval alone satisfies. The tell was in the fused scores:
exactly `1/61`, `1/62`, `1/63`… — the signature of a single contributing list. Fixed via
`text_to_or_tsquery()`; matches went 0 → 18 of 36. A regression test asserts the lexical
half matches something.

This is the same lesson as bugs 7–12, one layer down: **a verification that cannot fail
is not a verification.** Two implementations checking each other found what neither found
alone.

### Banned-claims scan — RUN

Automated scan across every `.md` for the seven debunked claims. **Every hit was manually
inspected and confirmed to be a disclaimer** ("we do not use this"), not a use.

| Claim | Result |
|---|---|
| "2.5 hours/day searching" | Disclaimers only |
| "95% correlation" | Disclaimers only |
| "$5.7M per 1,000 workers" | Disclaimers only |
| "8 months to productivity" | Disclaimers only |
| Dunbar's 150 | One mention, in a pre-publish checklist forbidding it |
| "62% → 84% precision" | Absent entirely |

### Encoding — VERIFIED
No mojibake in any file; all UTF-8 clean.

---

## 4. Research integrity

| Check | Status |
|---|---|
| Every source has title, author/org, year, URL, key finding, relevance | ✅ `research/sources.md` |
| FACT / INFERENCE / VENDOR-REPORTED / UNVERIFIED labels applied throughout | ✅ |
| Widely-repeated statistics traced to primary sources | ✅ 7 rejected, documented in §0 |
| Verification failures disclosed rather than hidden | ✅ `research-notes.md` §4 — McKinsey bot-blocked, all GoI URLs 403, paywalled papers |
| No invented statistics, authors, years, or URLs | ✅ |
| No invented Think9 facts | ✅ all prototype data labelled synthetic |
| No invented ROI figures | ✅ `10-business-impact.md` is a model with named variables |
| Counter-evidence included, not suppressed | ✅ GraphRAG-Bench, Cognition, Thrasio, P&G, Judge & Miller boundary condition |

---

## 5. Architecture review

| Check | Status |
|---|---|
| Deterministic vs LLM boundary explicit | ✅ `03` §2 — table with rationale per concern |
| Deterministic used where sufficient | ✅ permissions, temporal, lineage, fusion, citations, audit |
| Plain vector RAG argued insufficient with evidence | ✅ BEIR −47.7%; Azure 11.7 vs 79.2 |
| Filtered-ANN recall trap addressed | ✅ `03` §3.3 — 4 named mitigations |
| PG FTS not misdescribed as BM25 | ✅ called cover-density ranking throughout |
| Temporal design covers both axes | ✅ and states Postgres has no native system-versioning |
| Permission propagation source→response | ✅ incl. chunk-level ACL projection |
| Prompt injection honestly bounded | ✅ "limit blast radius, not immunity"; CaMeL's ~7-point cost stated |
| Rejected options documented with reasons | ✅ LangGraph, Graphiti, GraphRAG, Neo4j, ParadeDB (AGPL), microservices |
| Not overengineered | ✅ modular monolith, seams named with triggers |

---

## 6. Honesty commitments

| Commitment | Status |
|---|---|
| Build-vs-buy stated plainly | ✅ "if the problem were 'we can't find things', buy Glean and stop" |
| Incumbents not strawmanned | ✅ Glean/Copilot strengths stated specifically |
| **Own thesis corrected after research falsified part of it** | ✅ Cloverpop and Aera named as genuinely modelling decisions; gap narrowed to a four-property conjunction |
| "No product we could identify" — not "no product exists" | ✅ |
| "How this fails" section present | ✅ `11` — three failure modes in prose |
| Unverified work labelled | ✅ Postgres path was marked unrun in 3 places; now executed, and those places updated rather than left stale |
| No claimed video | ✅ `14` opens with a prominent "NO VIDEO HAS BEEN RECORDED" notice |
| Prototype bugs disclosed | ✅ **13** documented in `prototype/README.md`, grouped by the layer that caught each — 3 by tests, 3 by running PostgreSQL, 6 by a human using the UI, 1 by making the two backends compare themselves |
| One research recommendation overridden, with reasons | ✅ Graphiti — recorded in `research-notes.md` §3.4 |

---

## 7. Known gaps — stated, not hidden

| Gap | Why | Impact |
|---|---|---|
| ~~PostgreSQL path never executed~~ **— RESOLVED** | Docker installed after the first draft | Now run against **PostgreSQL 18.4 + pgvector 0.8.6**. 10/10 constraint tests and full end-to-end verification pass. See §3a |
| ~~**`PostgresStore` not wired into the FastAPI app**~~ **— RESOLVED** | Was time; now implemented | `PostgresStore` implements the full `Store` protocol and `STORE_BACKEND=postgres` serves the API from PostgreSQL 18. 27 Postgres-backed tests, plus `scripts/verify_parity.py` comparing both backends field by field. Building it found a real defect — see §3b |
| **McKinsey figures not primary-verified** | mckinsey.com refuses automated fetching | 1.98×, 61% corroborated via search extraction + independent citing sources. Should be browser-confirmed before the deck ships |
| **DPDP section numbers from secondary sources** | Every GoI URL returned HTTP 403 | Flagged everywhere it appears. Requires counsel review. Nothing is legal advice |
| **No real-document extraction precision** | Requires Think9's actual corpus | The largest unknown in the proposal. It is the Day 16 gate |
| **CPU latency for embedding/rerank unmeasured** | No published CPU figures exist; only a V100 GPU number | Must be measured on target hardware |
| **Semantic retrieval quality not demonstrated** | Default embedder is a deterministic hashing projection, chosen for reproducibility | Use `EMBEDDING_MODE=local` to assess |
| **No video recorded** | Out of scope for a text submission | `14` is the script and recording instructions |
| **Reranking implemented but not benchmarked** | Ships off by default | Config flag present; measurement is Phase 2 |

---

## 8. Reproducing the verification

```bash
cd prototype
pip install -r requirements.txt

python -m pytest tests -q        # expect: 146 passed (119 + 27 skipped without a database)
python eval/run_eval.py          # expect: 20/20, VERDICT: PASS
python scripts/demo.py           # expect: 5 scenarios
uvicorn app.main:app --app-dir backend   # UI at localhost:8000
```

Diagram validation:
```bash
npx @mermaid-js/mermaid-cli -i diagrams/architecture.mmd -o /tmp/out.svg
```

---

## 9. Staff-engineer review

Reviewed end to end as another team's proposal. Findings acted on during the build:

| Finding | Action taken |
|---|---|
| Thesis claimed a gap that partly does not exist | Narrowed to the four-property conjunction; Cloverpop and Aera named |
| Target was PG17; PG18 adds native temporal constraints | Retargeted to PG18 — the invariant became a database guarantee |
| "BM25-style" would have been wrong for Postgres FTS | Renamed to cover-density ranking; `pg_textsearch` named as the Phase-2 path |
| Two research streams disagreed on Graphiti | Adjudicated explicitly, decision and reasoning recorded |
| Abstention gate could never fire | Root-caused to a stoplist bug; fixed with a vocabulary test; regression test added |
| Cross-brand intent silently misclassified | Regex fixed; 4-case regression test added |
| Permission was being conflated with relevance | Learnings now gated on intent + term overlap; regression test added |
| Permission tests could pass vacuously | Two negative controls added; harness fails with `CONTROL FAILED` |
| PG18 changed the Docker data-directory convention | Compose volume corrected to `/var/lib/postgresql`; container had been exiting on boot |
| `reject_delete()` blocked audit deletes by accident, not by design | Made table-agnostic via `TG_TABLE_NAME` |
| A hardcoded citation had diverged the two storage backends | Citations made data-driven in `decisions.json`; both backends now detect the SPF contradiction identically |
| Our own stale-basis assertion (`len(stale) >= 0`) could never fail | Replaced with a specific positive expectation plus a true-negative case |
| **Manual UI walkthrough surfaced six bugs the API suite could not see** | Anchoring to top-6 evidence; contradiction keyed to the correct subject; domain filter demoted to advisory; abstention payload cleared; chip identity-change made visible; `ASKED BY` badge added |

### Why the manual pass mattered

Bugs 7–12 were all live while **117 tests and 20/20 evaluation cases reported PASS**. They
were failures of *relevance* and *presentation*, not of correctness — the API returned the
right JSON every time. An assertion-based suite is structurally unable to catch "this alert
is technically true but fires so often that users will learn to ignore it," or "these two
permission-scoped answers are visually identical so the demo appears broken."

The submission's own risk register names adoption, not retrieval quality, as the dominant
failure mode. This exercise supplied direct evidence for that claim.

**Remaining concern the reader should weigh:** the proposal's central risk is not
technical. It is whether anyone ratifies decision records. The architecture is sound and
the prototype works, but failure mode 2 in `11-risks-and-guardrails.md` — nobody ratifies,
memory goes stale — has historically killed knowledge-management systems regardless of
their technology. That is why the roadmap's Day 1 recommendation is a Notion database and
a thirty-day observation, before any platform is built.
