# 06 — Technology Stack & Justification

Every version below was verified against official documentation or PyPI metadata in August
2026. Where we could not verify something, it is marked. Where we rejected an option, the
reason is stated — a rejected option with a reason is more useful to a reviewing engineer
than a silent omission.

---

## 1. The selection table

| Technology | Purpose | Why selected | Alternatives considered | Trade-offs |
|---|---|---|---|---|
| **PostgreSQL 18** | Primary datastore: decisions, evidence, vectors, lexical index, lineage, audit | **PG18 added native `WITHOUT OVERLAPS` temporal constraints.** Bitemporal integrity becomes a database guarantee, not application logic. One store for relational, vector, lexical and graph-ish workloads | MySQL (no comparable vector/temporal story); Mongo (no temporal constraints); separate vector DB + RDBMS | PG FTS is not true BM25 (§3). No native system-versioning — transaction time is ours to build |
| **pgvector 0.8.6** | Dense vector index | Runs inside the same database — no second consistency domain, no sync pipeline. HNSW + iterative scans | Pinecone / Weaviate / Qdrant (managed, but a second datastore and a sync problem) | Post-filter recall trap must be actively mitigated (§4) |
| **Postgres FTS** (`tsvector` + GIN) | Lexical retrieval | Zero extra extensions, zero licensing risk, works on the stock image. Sufficient for MVP | `pg_textsearch` (true BM25); ParadeDB `pg_search` | **Not BM25** — no IDF, no saturation, no length normalization. Named Phase-2 upgrade |
| **Python 3.12** | Backend language | Compatible across the entire dependency set; the ecosystem for this work | 3.13 (some deps lag) | — |
| **FastAPI 0.141** | HTTP API | Async, Pydantic v2 typing, lifespan management, OpenAPI for free | Django (heavier); Flask (no async/typing story) | — |
| **psycopg 3.3** (`[binary,pool]`) | Postgres driver | Binary wheels on Windows (real dev-machine benefit), pooler-friendly, and the driver LangGraph would need if we ever reverse that decision | asyncpg (claims ~5× faster) | Speed edge is irrelevant next to a multi-second LLM call |
| **Hand-rolled state machine** | Agent orchestration | ~200 lines for a fixed 8-node DAG. Durable state in Postgres is *queryable* for audit; checkpoint blobs are not | **LangGraph 1.2.10** — rejected, §6 | We own the code; mitigated by LangGraph-shaped node contracts |
| **Anthropic Claude** via gateway | LLM inference | `claude-opus-5` for reasoning, `claude-haiku-4-5` for routing. Behind a provider abstraction so the model ID is one config value | OpenAI, Gemini, self-hosted | Provider dependency — mitigated by the gateway |
| **bge-small-en-v1.5** (384-dim, MIT) | Local embeddings | Best retrieval score of the small open models; 512-token window; MIT licence | all-MiniLM-L6-v2 (256-token window); Voyage AI (hosted) | `EMBEDDING_DIM` is config, never a constant — the Voyage swap is the obvious upgrade |
| **ms-marco-MiniLM-L6-v2** (Apache-2.0) | Cross-encoder rerank | 22.7M params, CPU-viable. **Off by default**, top-20 only | bge-reranker-base (~0.3B — ~10× compute, too heavy for CPU); Cohere/Voyage rerank (hosted) | Real latency cost; must be measured, not assumed |
| **Docker Compose** | Local environment | One command to a working stack; parity with production | Bare-metal install | Requires Docker Desktop + WSL2 on Windows |
| **pytest** | Testing | Standard; async support | unittest | — |
| **OpenTelemetry 1.44** | Observability | Vendor-neutral; auto-instrumentation for HTTP/DB | Vendor APM | **GenAI semconv is at "Development" status** (§8) |
| **Server-rendered HTML/CSS/JS** | Prototype UI | Zero build step, instant to run, nothing to install to see a decision card | Next.js + TypeScript (the production choice) | Not the production frontend — migration path documented |

---

## 2. PostgreSQL 18 — and why the version number matters

Most proposals name "PostgreSQL" without a version. Here the version *is* the argument.

**PG18 release notes, verbatim:** *"Allow the specification of non-overlapping PRIMARY KEY,
UNIQUE, and foreign key constraints… specified by `WITHOUT OVERLAPS` for PRIMARY KEY and
UNIQUE, and by `PERIOD` for foreign keys."*

That single feature means:

```sql
PRIMARY KEY (scope_key, valid_range WITHOUT OVERLAPS)
```

*"No two authoritative decisions for the same scope may overlap in valid time"* is now
enforced by the database. Without it, that invariant is application logic — which means it is
a bug waiting to happen in a system whose entire differentiator is temporal correctness.

**What PG does not give us, stated plainly.** The PG19 development docs confirm system time
*"can be emulated using triggers or external extensions"* — there is **no native
system-versioning**. Our transaction-time axis is maintained with a `BEFORE UPDATE/DELETE`
trigger that rejects mutation, fed by an append-only event log. Any proposal claiming
"Postgres does bitemporal out of the box" is wrong, and we would rather be the proposal that
says so.

Image: `pgvector/pgvector:0.8.6-pg18-trixie`, pinned in full for reproducibility.

---

## 3. Lexical retrieval: what we ship and what we call it

We ship native `tsvector` + GIN + `websearch_to_tsquery` + `ts_rank_cd`.

`websearch_to_tsquery` matters operationally: it **never raises a syntax error**, so it is
safe on raw user input. `ts_rank_cd` factors in term proximity (cover density).

**But it is not BM25**, and we do not say it is. It has no IDF, no term-frequency saturation,
and no document-length normalization. PostgreSQL's own docs concede *"it is impossible to
produce a fair normalization."*

### The Phase-2 upgrade, and one option rejected on licensing

| Extension | Status | Verdict |
|---|---|---|
| **`pg_textsearch`** (TigerData) | GA April 2026, **PostgreSQL licence**, PG17/18, adopted by Microsoft in Azure HorizonDB | **Phase-2 upgrade path.** Note: no official Docker image found — Phase 2 requires a custom image layered on `pgvector/pgvector` |
| **`pg_search`** (ParadeDB) | Mature, Tantivy-backed | **Rejected — AGPLv3.** Enterprise non-starter for a proprietary internal system |
| **`rum`** | Active repo, no clear tagged release | Not pursued — still `ts_rank`-family maths, not BM25 |

---

## 4. pgvector configuration — mitigating the filtered-ANN trap

pgvector's documentation states the problem exactly: *"If a condition matches 10% of rows,
with HNSW and default `hnsw.ef_search` of 40, only 4 rows will match on average."*

**Every Think9 Brain query is filtered** — by brand, by permission, by time. Left unmitigated,
this would silently return near-nothing and look like a relevance problem rather than a
configuration one.

Applied configuration:

```sql
-- Index
CREATE INDEX ON evidence_unit USING hnsw (embedding vector_cosine_ops)
  WITH (m = 16, ef_construction = 64);

-- Session
SET hnsw.ef_search = 100;
SET hnsw.iterative_scan = relaxed_order;   -- safe: we rerank downstream
```

Plus B-tree indexes on every filter column, and **per-brand partitioning of the vector index**
so cross-brand leakage requires crossing a physical boundary rather than merely a predicate
(OWASP LLM08: *Vector and Embedding Weaknesses*).

HNSW over IVFFlat: our corpus is small and we care about recall, not build time.

---

## 5. Hybrid fusion in SQL

Two CTEs, each `LIMIT 50–100` and each carrying the permission and temporal predicates
**inside** its own query, fused by RRF:

```sql
WITH lexical AS (
  SELECT id, ROW_NUMBER() OVER (ORDER BY ts_rank_cd(lexical, q) DESC) AS rank
  FROM evidence_unit, websearch_to_tsquery('english', :query) q
  WHERE lexical @@ q
    AND acl_groups && :allowed_groups        -- permission predicate, inside
    AND valid_range @> :as_of                -- temporal predicate, inside
  LIMIT 100
),
dense AS (
  SELECT id, ROW_NUMBER() OVER (ORDER BY embedding <=> :qvec) AS rank
  FROM evidence_unit
  WHERE acl_groups && :allowed_groups
    AND valid_range @> :as_of
  LIMIT 100
)
SELECT COALESCE(l.id, d.id) AS id,
       COALESCE(:w_lex / (:rrf_k + l.rank), 0) +
       COALESCE(:w_vec / (:rrf_k + d.rank), 0) AS score
FROM lexical l FULL OUTER JOIN dense d USING (id)
ORDER BY score DESC LIMIT 20;
```

Reference implementations verified: **Supabase** (k=50 default) and **Microsoft Azure
HorizonDB** (k=60). ParadeDB states the rationale for RRF over score addition precisely:
*"You can't just add BM25 scores to vector similarity scores. They're measured on completely
different scales."*

`rrf_k`, `w_lex`, and `w_vec` are **configuration, not constants** — see
`03-system-architecture.md §3.2` on why k=60 is a pilot-study artifact.

---

## 6. Orchestration: LangGraph evaluated and declined

**Verified:** `langgraph` 1.2.10, requiring `langchain-core<2,>=1.4.7`,
`langgraph-checkpoint>=4.1.0`, `langgraph-prebuilt`, `langgraph-sdk`. The Postgres
checkpointer requires psycopg3.

**Why we decline for the MVP:**

1. **Dependency surface.** Five packages including a large, fast-moving `langchain-core`, to
   orchestrate a fixed 8-node DAG expressible in ~200 lines.
2. **We already have the durable store.** LangGraph's headline value is checkpointing. A
   `runs` + `run_steps` table in Postgres gives durable state that is additionally
   **queryable** — for audit, for OTel correlation, for the DPDP audit trail. Checkpoint
   blobs are opaque by comparison.
3. **A fixed DAG is not an agent.** `add_conditional_edges` over a static topology is a
   `match` statement with ceremony. LangGraph earns its keep when the *model* decides the
   topology — cycles, dynamic fan-out — which we do not have.
4. **The `interrupt()` replay semantics are a live foot-gun.** The docs state that interrupts
   work by *re-running the node they were called from*, so any side effect before the
   interrupt re-executes. For nodes that write to memory or call an LLM, we would have to
   design idempotency around it — at which point we have done the hard part ourselves.

**How we keep the door open.** Nodes follow a LangGraph-shaped contract:

```python
async def node(state: State) -> dict[str, Any]:   # returns a partial-state patch
    ...
def route(state: State) -> str:                    # pure router per branch point
    ...
```

Migration is then mechanical. **We would reverse this decision** if the roadmap adds
cyclical planner/executor agents, cross-process pause/resume for approvals, or time-travel
debugging.

---

## 7. LLM layer

### Model selection

| Use | Model | Rationale |
|---|---|---|
| Query understanding, synthesis, contradiction assessment | `claude-opus-5` | Reasoning quality where judgment is required |
| Routing, classification, cheap extraction passes | `claude-haiku-4-5` | Cost/latency on mechanical work |

### API facts that must be right

These were verified against `platform.claude.com`, and getting them wrong would be
conspicuous:

- Model IDs take **no date suffix**. `claude-opus-5`, not `claude-opus-5-20260601`.
- **`temperature` and `top_p` are removed** on Opus 5 — passing them returns 400. Steering is
  via prompting.
- Extended thinking uses `thinking={"type": "adaptive"}`, **not** `budget_tokens`.
- Effort is set **inside** `output_config`: `{"effort": "medium"}`.
- Structured output via `messages.parse()` with a Pydantic model — this replaces the old
  assistant-prefill JSON-forcing trick, which now 400s.
- **`stop_reason: "refusal"` must be handled explicitly.** The API returns HTTP 200 with this
  stop reason; code that indexes `content[0]` unconditionally will crash.

### Prompt caching

Stable system prompt + tool definitions first, with one `cache_control` breakpoint. Minimum
cacheable prefix is **512 tokens on Opus 5** (model-dependent and non-monotonic across
models). Verify with `usage.cache_read_input_tokens` — a persistent zero across identical
prefixes means a silent invalidator, typically a timestamp or unsorted `json.dumps` in the
prefix.

### Embeddings — and an honest note on the provider

**Anthropic does not offer an embedding model.** Its documentation recommends Voyage AI. We
therefore use `bge-small-en-v1.5` locally for the MVP (MIT, 384-dim, no external dependency,
reproducible tests) and document `voyage-4` as the production upgrade — with the useful
detail that **`voyage-4-nano` is Apache-2.0 open-weight**, which makes it a clean upgrade with
no lock-in.

`EMBEDDING_DIM` is a config value and the pgvector column dimension is a migration parameter,
precisely so this swap is not a rewrite.

---

## 8. Observability — and a claim we decline to make

OTel auto-instrumentation covers HTTP and DB spans. For LLM and retrieval spans we emit
`gen_ai.*` attributes (`gen_ai.system`, `gen_ai.request.model`, `gen_ai.usage.input_tokens`,
…) manually.

**But the GenAI semantic conventions are at "Development" status** — not stable, not
release-candidate. Attribute names may change. We therefore:

- wrap span emission in a single `trace_llm_call()` helper, so a rename is a one-file change
- **do not claim "compliance with the OpenTelemetry GenAI standard,"** because there is not a
  stable one to comply with

A reviewer who knows the semconv status will notice a proposal that claims otherwise.

---

## 9. Frontend: prototype vs production

**Prototype:** server-rendered HTML/CSS/vanilla JS from FastAPI. No build step, no
`npm install`, no toolchain. `docker compose up` and the decision card renders.

**Production:** Next.js + TypeScript, as the brief specifies. The migration path is
straightforward because the prototype's API is already JSON-first — the server-rendered
templates consume the same endpoints a React client would.

We chose the simpler option deliberately: the prototype exists to prove the *reasoning layer*
— decision reconstruction, temporal validity, permission enforcement — and a build toolchain
adds risk and setup friction without proving anything additional.

---

## 10. Verified dependency set

```toml
requires-python = ">=3.12,<3.13"

fastapi           = ">=0.141,<0.142"
uvicorn           = { extras = ["standard"], version = ">=0.34" }
pydantic          = ">=2.9,<3"
pydantic-settings = ">=2.0"

psycopg    = { extras = ["binary","pool"], version = ">=3.3,<4" }
sqlalchemy = { extras = ["asyncio"], version = ">=2.0,<2.1" }
alembic    = ">=1.13"
pgvector   = ">=0.5,<0.6"

anthropic  = ">=0.121,<0.122"

# optional extra: local-models
sentence-transformers = ">=5.7,<6"
torch                 = ">=2.13,<3"     # CPU wheels

opentelemetry-api                      = ">=1.44,<2"
opentelemetry-sdk                      = ">=1.44,<2"
opentelemetry-instrumentation-fastapi  = "==0.65b0"   # pin exact: pre-1.0 track

pytest         = ">=8.0"
pytest-asyncio = ">=0.24"
httpx          = ">=0.27"

# NOT included, by decision:
# langgraph  — see §6
# graphiti   — no Postgres backend; see 03-system-architecture.md §4
```

**Pinning policy:** pin OTel instrumentation packages *exactly* (pre-1.0, breaking changes
between minors). Never float `anthropic` — model-parameter validation changes between
generations. Caret-range the rest. Commit the lockfile.

---

## 11. Windows-specific notes

The development machine for this submission runs Windows 11, so these are real rather than
theoretical:

- `psycopg[binary]` ships Windows wheels — no build toolchain needed
- `torch` on PyPI provides CPU wheels for Windows; wheels are large (~200MB+), so budget
  setup time. *(We flag as unverified whether PyPI's default Windows torch wheels are
  strictly CPU-only — confirm with `torch.cuda.is_available()` on the target machine.)*
- Hugging Face model downloads go to `%USERPROFILE%\.cache\huggingface`; set `HF_HOME` or
  pre-bake models into the image for restricted networks, and `HF_HUB_OFFLINE=1` for
  reproducible CI
- **Windows `MAX_PATH` (260 chars)** can break deep `site-packages` + HF cache paths — enable
  long paths or keep the repo near the drive root
- Keep the project inside the WSL2 filesystem for Docker bind-mount performance; use a
  **named volume** for `pgdata` to avoid NTFS permission problems
- Add `.gitattributes` with `* text=auto eol=lf` so init SQL and shell scripts do not get
  CRLF inside Linux containers
- Use `pathlib.Path` and explicit `encoding="utf-8"` everywhere

---

## 12. Cost profile

No invented figures. The variables that drive cost, and their shape:

| Driver | Scaling | Control |
|---|---|---|
| Embedding at ingest | One-time per document version | Local model = compute only, no per-token fee |
| Decision extraction | Per document; the dominant LLM cost | Haiku for the first pass; Opus only on candidates |
| Query-time synthesis | Per query | Prompt caching on the stable prefix |
| Reranking | Per query, if enabled | Off by default; top-20 only |
| Postgres | Storage + IOPS | Single instance is ample at MVP scale |

**What Think9 should measure before committing**: cost per ratified decision record, and cost
per query at p50/p95. Both are instrumented in the prototype's audit log. We deliberately do
not publish a rupee figure we have not measured.

---

**Next:** [`07-evaluation.md`](07-evaluation.md) — how Think9 proves this works before
trusting it.
