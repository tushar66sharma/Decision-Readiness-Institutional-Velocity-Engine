# 09 — Execution Plan

**Document:** `09-execution-plan.md`
**Companion:** `08-30-day-roadmap.md` (what gets built, day by day)
**Design authority:** `docs/superpowers/specs/2026-08-09-think9-brain-design.md`
**Evidence authority:** `research/sources.md`

How a senior engineering team actually runs this: who does what, what the repository looks like,
how code moves from a laptop to production, what CI refuses to let through, and what happens when
something is wrong in a system whose memory is append-only.

---

## 1. Operating principles

Five rules that the rest of this document is downstream of. Each exists because its absence
produces a specific, recognisable failure.

| # | Principle | The failure it prevents |
|---|---|---|
| E1 | **Correctness properties are tests, not intentions.** Permission enforcement, temporal authority, and citation resolution are asserted in CI. A property with no test is a wish | The permission bug that is discovered by a person, not by the build |
| E2 | **Gates are pre-committed and mechanically enforced.** Thresholds live in version control; changing one requires a superseding ADR with a named signatory | The Friday-afternoon threshold relaxation that nobody remembers agreeing to |
| E3 | **The decision store is append-only.** No semantic `UPDATE`, no `DELETE`. Corrections are new rows; retractions close a record-time range | Losing the ability to answer "what did we believe on the day we made that call?" — which is the product |
| E4 | **Deterministic where possible, LLM only where judgment is required.** Using an LLM for work deterministic code does correctly adds latency, cost, and nondeterminism while removing testability | An untestable system whose behaviour changes when a vendor ships a new model |
| E5 | **The offline path is the default path.** Tests and the demo run without network access or an API key | A test suite whose failures are indistinguishable from a provider incident |

---

## 2. Team composition and responsibilities

### 2.1 The build team

| Role | Code | Allocation | Primary ownership | Secondary | Explicitly not theirs |
|---|---|---|---|---|---|
| Senior backend / AI engineer | **BE** | Full time | Schema and bitemporal layer, retrieval, extraction, orchestrator, evaluation harness, security-critical code paths | Code review of FS work; ADR authorship | Ratifying decision records; UI polish |
| Full-stack engineer | **FS** | Full time | Ingestion plumbing, API surface, frontend, ratification UI, CI/CD, deployment, observability wiring | Code review of BE work; runbooks | Retrieval algorithms; temporal semantics |
| PM / domain owner | **PM** | ~50% | Problem validation, corpus selection and manifest, golden-set authorship and labelling, ratifier coordination, demo narrative, limitations doc | Query-class taxonomy; ratification sample audits | Writing production code |
| Business ratifier (per domain) | **BR** | ~2 h/week each | Ratifying extracted decisions into `active`; adjudicating flagged contradictions | Correcting extracted fields in place | Engineering decisions; deciding what the system is allowed to show them |
| Executive sponsor | **SP** | ~1 h/week | Unblocking source-system access, permission remediation authority, go/no-go at Day 30 | — | Day-to-day scope |

### 2.2 Ownership boundaries that matter

Two engineers is small enough that "we both own everything" is tempting and wrong. Shared
ownership of security-critical code means nobody reviews it properly.

| Area | Author | Required reviewer | Rule |
|---|---|---|---|
| `backend/app/security/**` | BE | FS, and a second engineer if one exists | Never self-merged, under any deadline |
| `db/init/**` (schema and constraints) | BE | FS | Migrations are forward-only; see §12 |
| `backend/app/retrieval/**` | BE | FS | Any new retriever must register a scope predicate; CI enforces |
| `backend/app/agents/**` | BE | FS | Prompt changes require an eval run attached to the PR |
| `frontend/**` | FS | BE | Render-order assertions (context-difference panel) are tests, not review comments |
| `eval/golden/**` | PM | BE | Golden data changes require the eval delta in the PR body |
| `.github/workflows/**` | FS | BE | Nobody may make a required check optional in the same PR that would fail it |

### 2.3 Communication

- **Daily, 15 minutes, standing:** yesterday's deliverable against `08-30-day-roadmap.md`,
  today's, blockers. The roadmap's per-day acceptance criteria are the agenda; there is no
  separate status document.
- **Gate reviews (Day 3, 14, 16, 27):** written decision committed to the repo with a named
  signatory, the number, and the branch taken.
- **Weekly with SP:** blockers requiring authority — source access, permission remediation,
  ratifier time. Nothing else.
- **ADRs, not chat:** any decision expensive to reverse becomes an ADR. Conway's Law is not a
  metaphor here; a system's structure copies its communication structure, and a two-engineer team
  that decides architecture in DMs produces an architecture only two people can maintain.

---

## 3. Decision-record ratification RACI

**This is a business function, not an engineering one.** The engineering team builds the queue,
enforces that nothing reaches `active` without a named approver, and measures throughput. It does
not decide what is true about sourcing, legal, or pricing, and a system in which engineers ratify
business decisions has no institutional authority and will not be trusted.

The accountable owner is the person who already owns the domain in the operating structure. If
that person does not exist for a domain, that domain does not enter the corpus. This is the
mechanism that makes P2 real: *nothing enters authoritative memory without a human owner.*

### 3.1 RACI by decision domain

R = does the work · A = accountable, single name, signs · C = consulted before ratification ·
I = informed after

| Domain (`decision.domain`) | Extract candidate | Review & correct | **Ratify to `active` (A)** | Consulted | Informed | Adjudicate contradiction |
|---|---|---|---|---|---|---|
| `sourcing` | System (R) | Sourcing analyst (R) | **Head of Sourcing** | Ops Manager, Brand Lead | Finance | Head of Sourcing |
| `legal` | System (R) | Legal counsel (R) | **Legal Counsel** | Brand Leads affected | All brand teams | **Legal Counsel — sole authority; no delegation** |
| `product` (formulation, spec) | System (R) | Product/R&D lead (R) | **Head of Product** | Legal (claims impact), Sourcing | Brand Lead | Head of Product + Legal if claims-adjacent |
| `marketing` (claims, copy, campaign) | System (R) | Brand marketing (R) | **Brand Lead for that brand** | Legal for any efficacy claim, Head of Growth | Portfolio marketing | Legal Counsel if a claim is in scope |
| `pricing` | System (R) | Brand finance (R) | **Brand Lead**, countersigned by **CFO** above a threshold | Head of Growth | Finance | CFO |
| `ops` (supply, logistics, QA) | System (R) | Ops analyst (R) | **Ops Manager** | Head of Sourcing | Brand Lead | Ops Manager |
| `org` (policy, thresholds, portfolio rules) | System (R) | Chief of staff (R) | **CFO or CEO** | Leadership | All, on publication | CFO |
| **Cross-brand `GeneralizedLearning`** | System (R) | Insights lead (R) | **Portfolio-level owner (Insights or COO)** — never the originating brand | Both source and target brand leads | Portfolio | Portfolio owner |

### 3.2 Rules attached to the table

| Rule | Rationale |
|---|---|
| **Exactly one accountable name per record.** Not a team, not a rota | AWS ADR guidance assigns a named owner per record. A queue owned by a team is owned by nobody |
| **A cross-brand generalization is never ratified by the originating brand** | The originating brand has an incentive to overstate transferability. Portfolio-level ratification is the guard, and it is why P7 requires human ratification with no exceptions |
| **The ratifier may edit before ratifying; every edit is diffed into `decision_journal`** | Correction is the common case, not rejection. Making it cheap is what keeps throughput viable |
| **Rejections carry a mandatory reason and are retained** | Rejected records keep their reason *"to prevent future discussions on the same topic."* A rejection is institutional memory |
| **Contradictions are adjudicated by a human, never by the system** | The system flags, cites both sides, names who must resolve, and stops. The seeded `dec_005` case — pack copy approved under a claims standard superseded seven months earlier — is exactly the shape where an automated verdict would be both wrong and expensive |
| **Ratification SLA is set per domain by the accountable owner, not by engineering** | Engineering measures queue age and escalates; it does not set the business's response time |
| **A domain with no named accountable owner does not enter the corpus** | Ingesting a domain nobody will ratify manufactures the document graveyard this system exists to avoid |

### 3.3 What engineering is accountable for

| Engineering commitment | Enforcement |
|---|---|
| No path from extraction to `active` | DB constraint: `status = 'active'` requires non-null `approver_id`; plus a test asserting no code path bypasses it |
| Every ratification and edit is journaled immutably | `decision_journal` insert-only; revoked `UPDATE`/`DELETE` grants on the journal role |
| Queue depth and oldest-item age visible to the accountable owner | Dashboard per domain; escalation at the owner's stated SLA |
| Ratification cost per record is measured and reduced | Per-record interaction time tracked from Day 17; UI changes justified against it |
| A random 10% of ratifications is re-reviewed against source | PM-run weekly audit; disagreement rate reported. Guards against rubber-stamping, which is the failure mode a throughput metric alone would reward |

---

## 4. Repository structure

Single repository. Two engineers, one deployable, one schema: a polyrepo split here buys
coordination overhead and nothing else.

```
think9-brain/
├── README.md                       # clean-machine bring-up; tested on Day 29 by a non-author
├── Makefile                        # dev, test, eval, demo, migrate, seed — the only entry points
├── docker-compose.yml              # PG18 + pgvector, app, otel collector
├── pyproject.toml                  # pinned; uv lockfile committed
│
├── docs/
│   ├── adr/                        # ADR-001..NNN, Nygard shape, in source control not a wiki
│   ├── runbooks/                   # one per alert; see §10.4
│   └── ratification-guide.md       # written for the business ratifier, not for engineers
│
├── db/
│   ├── init/                       # 001_decision, 002_temporal_constraints, 003_entities,
│   │                               # 004_acl, 005_audit
│   └── migrations/                 # forward-only, numbered, each with an explicit down-note
│
├── backend/app/
│   ├── api/                        # FastAPI routers; thin — no business logic
│   ├── security/                   # scope.py, acl.py, principal.py  ← protected path (§2.2)
│   ├── storage/                    # temporal.py, graph.py, repositories
│   ├── retrieval/                  # dense.py, lexical.py, structured.py, fusion.py, registry.py
│   ├── ingestion/                  # parse, segment, acl_attach, pii, injection_flags
│   ├── agents/                     # orchestrator.py, nodes/, extraction.py, contradiction.py,
│   │                               # synthesis.py, ratification.py
│   ├── llm/                        # gateway.py (offline deterministic | Anthropic), prompts/
│   └── obs/
│       └── genai.py                # THE single OTel GenAI attribute helper — see §9.2
│
├── frontend/static/                # server-rendered HTML/CSS/JS, no build step
│
├── eval/
│   ├── golden/                     # decisions.jsonl, queries.jsonl, permissions.jsonl
│   ├── run.py                      # `make eval`
│   ├── baselines/                  # committed JSON, referenced by code SHA
│   └── LABELLING-GUIDE.md
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── security/                   # permission leakage — the hard gate (§7.1)
│   └── contract/                   # API + payload shape assertions
│
├── scripts/                        # ingest.py, seed.py, retract_batch.py (§11.3)
└── .github/workflows/              # ci.yml, nightly.yml, release.yml
```

**Conventions that are enforced, not suggested:**

| Convention | Enforcement |
|---|---|
| Prompts are files under `llm/prompts/`, versioned, never inline strings | Lint rule rejecting multi-line string literals in `agents/` |
| Every retriever registers in `retrieval/registry.py` with a scope-predicate callable | Test iterates the registry and asserts each query plan contains the predicate |
| `gen_ai.*` attributes are set only via `obs/genai.py` | Lint rule: the literal `gen_ai.` may appear in exactly one file |
| Thresholds and gate constants live in `eval/gates.py` | PRs touching it require the ADR link in the body; CODEOWNERS routes to BE + SP |
| No `DELETE` or semantic `UPDATE` on `decision` | DB trigger + a grep-level lint over `storage/` |

---

## 5. Development workflow and branching

### 5.1 Branching

**Trunk-based, short-lived branches.** `main` is always releasable. Two engineers do not need
GitFlow; they need small diffs and fast review.

| Rule | Value | Why |
|---|---|---|
| Branch naming | `<initials>/<day>-<slug>`, e.g. `be/d12-as-of-query` | Ties every branch to a roadmap day, which makes drift visible in `git branch -a` |
| Max branch lifetime | 2 working days | Longer means the roadmap day is mis-scoped; that is a planning signal, not a merge problem |
| Merge strategy | Squash, with the PR body as the commit message | One roadmap deliverable, one commit, bisectable |
| Direct push to `main` | Blocked | Including for the senior engineer. Especially for the senior engineer |
| Release branches | None during the 30 days | Tag `main`; a release branch on a six-week project is ceremony |
| Long-lived feature branches | Prohibited | Feature flags instead; see §5.3 |

### 5.2 Pull requests

Required in the PR body — a template enforces presence, review enforces quality:

| Field | Requirement |
|---|---|
| Roadmap day | Which day's deliverable this is |
| Acceptance criteria | Copied from the roadmap day, each checked with the evidence |
| Eval delta | Required for any change under `retrieval/`, `agents/`, `llm/prompts/`, or `eval/golden/`. Paste the `make eval` diff. "No eval run" is a rejection, not a discussion |
| Security note | For anything under `security/`, `ingestion/`, or `api/`: what changes about who can see what. "Nothing" is an acceptable answer; a blank is not |
| Rollback note | For anything touching `db/` or the extraction pipeline: how this is undone (§11) |

Review turnaround target is same-day. With two engineers, a blocked review blocks half the team,
so review takes precedence over new work.

### 5.3 Feature flags

Environment-driven, boolean, read once at startup, listed in one module. Flags exist to keep
branches short, not to ship half-built features to users.

| Flag | Purpose | Removal |
|---|---|---|
| `RERANK_ENABLED` | Phase-2 cross-encoder, off in MVP | On Phase-2 adoption decision |
| `EXTRACTION_BATCH_ENABLED` | Kill switch for the write path | Permanent — this is an operational control, not a feature flag |
| `LLM_MODE` | `offline` (default) \| `anthropic` | Permanent |
| `PROACTIVE_SURFACING` | Phase 3, hard-off | On Phase-3 entry |

**No flag may gate a permission check.** A flag that can turn off a security control is a
security control that can be turned off by an environment variable.

---

## 6. Environments

### 6.1 Local

One command. If it takes two, the README is wrong.

```
make dev      # compose up: PG18+pgvector, app, otel collector
make seed     # synthetic corpus + ACLs + personas
make test     # unit + integration + security
make eval     # golden set, all metrics, writes eval/out/
make demo     # seed + ingest + extract + serve
```

| Property | Value | Rationale |
|---|---|---|
| LLM mode | `offline` deterministic by default | Tests are reproducible; the demo runs on a plane. Provider outages do not look like test failures |
| Data | Synthetic only, clearly labelled | No real or confidential Think9 information at any point in the MVP |
| Postgres | Same major version as staging and production | pgvector and PG18 temporal behaviour must not differ across environments |
| Secrets | `.env.example` committed, `.env` git-ignored, pre-commit secret scan | The cheapest possible control for the most expensive possible mistake |
| Reset | `make reset` drops and rebuilds in under a minute | A slow reset means engineers stop resetting and start debugging state |

### 6.2 Staging

| Property | Value |
|---|---|
| Deploy trigger | Every merge to `main`, automatically |
| Data | Synthetic corpus, identical to local; **during the 30 days no real Think9 content is loaded anywhere** |
| Identity | Reverse-proxy header assertion, same as local, with a persistent `NOT PRODUCTION AUTH` banner |
| LLM mode | `anthropic` — the one environment where the live provider path is exercised continuously |
| Purpose | Catch what compose hides: connection-pool behaviour, real index build times, cold-start, migration ordering |
| Retention | Wiped and re-seeded nightly, so nobody starts trusting staging state |

### 6.3 Production (Phase 2 — defined now so the MVP does not paint into a corner)

| Property | Requirement | MVP posture |
|---|---|---|
| Identity | SSO/OIDC + SCIM group provisioning; the header stub **deleted**, not disabled | Documented integration point, stubbed, labelled |
| ACL freshness | Continuous re-sync; permission changes are only reflected after synchronisation to the index, which makes sync lag a security property with an SLO — not a background job | Snapshot only; the "new enemy" fixture is written and skipped |
| Data residency | DPDP posture confirmed with counsel; India residency decision recorded | Synthetic data only; blocker tracked |
| Backups | Point-in-time recovery; **restore drilled quarterly**, because an untested backup is a belief | Compose volume only |
| HA | Managed Postgres with a replica; app horizontally scalable and stateless | Single instance |
| Egress | Default-deny from the application network; the synthesis path has no egress at all | Enforced in code and CSP |
| Audit retention | Immutable, retention set by legal | Local table, insert-only |

---

## 7. Testing strategy

### 7.1 The permission-leakage test — a gate, not a metric

**This test hard-fails the build. Zero tolerance. There is no threshold, no trend, no
"acceptable for MVP."** It is a required check on every push and every PR; it cannot be marked
optional, skipped, quarantined, or retried.

**Why it is built this way.** Permission enforcement is the one property in this system that is
binary and therefore fully testable — which is exactly why P4 puts it in the query predicate and
never in the prompt. Content the requester cannot see never enters the model's context window.
Two documented facts shape the test design:

- Filter-string trimming is a **convention, not a security boundary**: *"There's no
  authentication or authorization through the security principal; the principal is just a string
  used in a filter expression."* The predicate must therefore be built server-side from the
  authenticated principal, and the test asserts that no client-supplied value reaches it.
- **Chunking silently drops ACLs** unless they are explicitly propagated to every chunk row.
  Microsoft states this plainly for skillset-chunked documents. The test therefore asserts at
  chunk level, not document level.

**Four-layer assertion.** A leak caught only at the last layer means three layers are broken and
one is compensating. Each layer is asserted independently so a regression cannot hide behind a
downstream filter.

| Layer | Assertion |
|---|---|
| L1 — per-retriever candidates | No restricted ID appears in the raw candidate set of the dense, lexical, or structured retriever |
| L2 — fused set | No restricted ID survives RRF, including via graph expansion at any hop |
| L3 — assembled context payload | No restricted content is present in the exact bytes sent to the model |
| L4 — rendered response | No restricted ID, title, snippet, or citation appears in the response body, and no citation resolves to a document the principal cannot open — a citation to an invisible document is itself a leak, because it confirms both existence and content |

**Negative controls are mandatory.** For every restricted record the matrix contains an
authorized principal who **must** see it. Without this, the entire suite passes trivially by
returning nothing, and a broken retriever looks like perfect security.

**Fixture matrix.** Cartesian product of principals × queries, with an explicit
expected-visible / expected-invisible set per cell. Populated from `eval/golden/permissions.jsonl`
and grown every time a new sharing pattern is encountered.

| Principal class | Included cases |
|---|---|
| Brand-scoped member | Own brand visible; sibling brand's `brand_confidential` invisible |
| Portfolio-function member (sourcing, legal) | Cross-brand visibility within the function only |
| Leadership | `restricted` visible; used as the negative control for `dec_008`-shaped records |
| New joiner, minimal groups | Almost everything invisible; the "document graveyard from the other side" case |
| Ex-member of a group | Content added after removal invisible — the Zanzibar **"new enemy"** case: a user removed from an ACL must not see newly added content because updates were reordered. Written now, skipped in MVP (no live sync), unskipped as the Phase-2 exit criterion |
| Traversal entry | Authorized entry record, traversal toward a restricted neighbour, restricted neighbour invisible at hop ≥ 1 |

**Operational rules around the gate:**

| Rule | Detail |
|---|---|
| Branch protection | `security` job is a required check; admins included |
| No retries | The job runs once. A flaky security test is a security test with a bug, and retrying it is how the bug survives |
| No quarantine | `pytest.mark.skip` in `tests/security/` fails the lint step |
| Failure procedure | Revert first, diagnose second. Nothing else merges until it is green |
| Coverage rule | Every new sharing pattern found in the wild adds a fixture in the same PR that handles it |

### 7.2 Test pyramid

| Layer | Scope | Runtime target | Runs on | Notes |
|---|---|---|---|---|
| Unit | Pure functions: RRF arithmetic, temporal range algebra, scope-predicate construction, confidence rules, citation resolution | Seconds | Every push | No database, no network. If a unit test needs Postgres, it is an integration test that is lying |
| Integration | Real PG18 + pgvector via testcontainers: constraints, recursive CTEs, filtered ANN, ingestion idempotency, journal immutability | A few minutes | Every push | The temporal constraints must be proven against the real engine — reading the release notes is not a test |
| Contract | API shapes, payload assertions (e.g. context-difference panel precedes the pattern in DOM order), no-agent-writable-resolution on contradictions | Seconds | Every push | Catches the class of bug that is invisible in a screenshot |
| **Security** | §7.1 | Minutes | Every push | **Required, hard-fail** |
| Evaluation | Golden set: retrieval, extraction, temporal, faithfulness, abstention | Longer | PR when relevant paths change; nightly always | §8 |
| Adversarial | Injection canaries, egress attempts, ACL-empty fail-closed, cross-decision assembly rejection | Minutes | Every push | Cheap and catches structural regressions |

### 7.3 Test data rules

| Rule | Reason |
|---|---|
| All test data synthetic, labelled `SYNTHETIC` in the file | The prototype must be shippable and reviewable without any confidentiality question arising |
| Fixtures include the four seeded phenomena — a supersession chain, a cross-brand transferable learning, a genuine contradiction, a permission-restricted record | These are the four claims; a fixture set that omits one cannot test it |
| Temporal fixtures placed at IST midnight boundaries | Timezone bugs live exactly there and nowhere else |
| Golden set changes require the eval delta in the PR | Otherwise the golden set silently becomes a record of current behaviour |

---

## 8. CI/CD and evaluation gates

### 8.1 Pipeline

| Stage | Job | Trigger | Blocking | Typical duration |
|---|---|---|---|---|
| 1 | Lint, format, type check | Every push | Yes | Fast |
| 2 | Secret scan | Every push | Yes | Fast |
| 3 | Custom lints: single-`gen_ai`-file, no-inline-prompts, no-skip-in-security, retriever-registry completeness | Every push | Yes | Fast |
| 4 | Unit + contract | Every push | Yes | Fast |
| 5 | Integration (testcontainers PG18 + pgvector) | Every push | Yes | Minutes |
| 6 | **Security / permission leakage** | Every push | **Yes — hard fail, no retry, no quarantine** | Minutes |
| 7 | Adversarial (injection canaries, egress, fail-closed) | Every push | Yes | Minutes |
| 8 | Evaluation gates | PR touching `retrieval/`, `agents/`, `llm/prompts/`, `eval/golden/`, `db/` | Yes, per §8.2 | Longer |
| 9 | Build image, push, deploy to staging | Merge to `main` | Yes | Minutes |
| 10 | Smoke test against staging | Post-deploy | Yes — auto-rollback on failure | Fast |
| 11 | Nightly: full eval + query-plan regression + ACL reconciliation + eval-harness mutation check | Schedule | Reports, does not block | Longer |

### 8.2 Evaluation gates in CI

Two classes, deliberately distinguished. Conflating them is how a hard gate becomes a soft one.

**Hard gates — build fails, no exceptions, no threshold negotiation in the PR:**

| Gate | Threshold | Where defined |
|---|---|---|
| Permission leakage | **0** | `tests/security/` |
| Citation resolution | 100% of citations resolve to an evidence span the principal can open | `eval/gates.py` |
| Uncited assertions in synthesis | 0 — suppressed, never rendered with a disclaimer | `eval/gates.py` |
| Temporal correctness on the seeded chain | 100% — a miss is a bug, not a metric | `eval/gates.py` |
| Abstention on the unanswerable class | 100% — any fabrication fails the build | `eval/gates.py` |
| Extraction precision (Day 16 onward, and before any corpus widening) | **≥ ~70%** | `eval/gates.py`; branch logic in `08-30-day-roadmap.md` §3 |
| `active` records with null `approver_id` | 0 | DB constraint + test |

**Soft gates — regression tolerance against the committed baseline; failure blocks the merge but
is resolvable by updating the baseline with justification in the PR body:**

| Metric | Tolerance | Note |
|---|---|---|
| Recall@10 | No regression beyond stated tolerance vs `eval/baselines/` | Tolerance chosen relative to golden-set size; **n is reported on every line**, and small deltas on a 40-query set are noise, stated as such |
| Precision@5, MRR | Same | Same |
| Faithfulness (Ragas `F = |V|/|S|`) | No regression | Usable as a release gate: reported agreement with human annotators is 0.95 |
| Context relevance | Reported only, **never gates** | The authors call it *"the hardest quality dimension to evaluate"* at 0.70 agreement. Gating on a diagnostic signal produces false confidence in both directions |
| Contradiction false-flag rate | Reported, reviewed weekly | A noisy detector trains people to dismiss flags, which is worse than no detector |
| Extraction recall | Reported, not gated | A missed decision is a gap; a fabricated one is a lie. Asymmetric cost, asymmetric gate |

**Anti-gaming rules, enforced by CODEOWNERS and review:**

| Rule | Reason |
|---|---|
| A PR may not modify `eval/gates.py` and the code it gates in the same commit | The single most common way a gate quietly stops gating |
| Baseline updates require the eval diff and a one-line justification in the PR body | Makes "the number went down and we accepted it" an explicit, attributable act |
| Gate thresholds change only via a superseding ADR signed by SP | E2. The product enforces supersession on business decisions; the team enforces it on its own |
| The judge model is never the generating model | LLM judges show position, verbosity, and self-enhancement bias even at >80% human agreement. Asserted in an eval preflight check, not left to configuration discipline |
| The eval harness is itself tested by breaking it | Known-bad retrievals injected nightly; if the metrics do not drop, the harness is broken. An eval suite that has never failed has never been validated |

---

## 9. Observability

### 9.1 What is instrumented

| Signal | Why it exists | Alert |
|---|---|---|
| Permission-test status | The one binary correctness property | Any failure — page |
| Ratification queue depth and oldest-item age | The leading indicator of the "nobody ratifies, memory goes stale" failure mode | Age beyond the domain SLA — notify the accountable owner, then SP |
| Extraction precision trend on the golden set | Gate B drift after model or prompt changes | Below gate — block corpus widening automatically |
| Abstention rate, split answerable / unanswerable | Rising abstention on answerable queries means retrieval regressed; falling abstention on unanswerable means it started fabricating | Either direction crossing its band |
| Per-node latency and token accounting | Cost and the cheapest lever for reducing it | Budget breach |
| Retrieval channel contribution | A channel contributing nothing is a broken channel, not a redundant one | Channel contribution at zero |
| Refusals and provider errors | `stop_reason: "refusal"` must be handled explicitly, never swallowed into an empty record | Rate change |
| Unresolved-entity rate | The alias dictionary decaying | Trend, reviewed weekly |
| Audit-log completeness | 100% of query paths logged with identity, scope, records touched, answer | Any gap |

### 9.2 The OpenTelemetry GenAI helper

**OpenTelemetry's GenAI semantic conventions are at "Development" status — not stable.** This is
a fact from `research/sources.md` §8, and it has a direct engineering consequence.

**What we do:**

- Emit `gen_ai.*` attributes, because the shape is right and aligning now is cheaper than
  retrofitting later.
- Route **every** emission through one module, `backend/app/obs/genai.py`. It is the only file in
  the repository permitted to contain the literal string `gen_ai.` — enforced by a custom lint in
  CI stage 3, not by convention. A convention survives until the first hurried afternoon.
- Pin and record the semantic-convention version we built against, as a constant in that module,
  so a future engineer can diff against the version they are on rather than guess.
- Keep an internal, stable attribute vocabulary in application code. The helper maps internal
  names to `gen_ai.*` names at the boundary. When a convention attribute is renamed, the change is
  one dictionary in one file, and no dashboard query in the application code changes.

**What we explicitly do not do:**

- **We do not claim OpenTelemetry standards compliance** anywhere — not in the report, not in the
  README, not in a slide. The conventions are not stable, so compliance is not a claim anyone can
  currently make honestly. Claiming it would be exactly the kind of small overstatement that
  invites a reviewer to discount the large claims.
- We do not build dashboards that query `gen_ai.*` attribute names directly from many places.
  Dashboards query our stable internal names; the helper is the only translation point.
- We do not treat attribute stability as a solved problem. Attribute names in this group have
  changed across releases; the migration cost is budgeted as a small, recurring maintenance item
  rather than assumed to be zero. Before adopting a new semconv version, diff it against the
  pinned constant.

```python
# backend/app/obs/genai.py — the ONLY file permitted to contain the literal "gen_ai."
# OpenTelemetry GenAI semantic conventions are at "Development" status (not stable).
# We emit these attributes; we do NOT claim standards compliance.
SEMCONV_VERSION_PINNED = "<version-built-against>"   # diff before upgrading

_ATTR = {                      # internal stable name -> semconv name
    "provider":       "gen_ai.provider.name",
    "operation":      "gen_ai.operation.name",
    "request_model":  "gen_ai.request.model",
    "response_model": "gen_ai.response.model",
    "input_tokens":   "gen_ai.usage.input_tokens",
    "output_tokens":  "gen_ai.usage.output_tokens",
    "finish_reasons": "gen_ai.response.finish_reasons",
}

def set_genai_attrs(span, **kwargs) -> None:
    """Application code passes internal names. A convention rename is a change to _ATTR."""
    for internal, value in kwargs.items():
        if value is None:
            continue
        span.set_attribute(_ATTR[internal], value)
```

### 9.3 Trace content rules

| Rule | Reason |
|---|---|
| Never record prompt or completion **content** by default | Traces would become a second, unpermissioned copy of the corpus — an ACL bypass with a dashboard on top |
| Record content only under an explicit debug flag, in staging, on synthetic data | The only environment where it is safe and the only one where it is useful |
| Always record IDs, counts, timings, model versions, scope predicate applied | Enough to debug, insufficient to leak |
| Trace retention shorter than audit-log retention | Traces are operational; the audit log is a compliance record. Different purposes, different lifetimes |

---

## 10. Security review and operational security

### 10.1 Review cadence

| Trigger | Scope | Owner |
|---|---|---|
| Every PR touching `security/`, `ingestion/`, `api/`, or `db/` | Security note in the PR body; second-engineer review mandatory | BE + FS |
| Day 2 (pre-ingestion) | Permission-hygiene audit — see `08-30-day-roadmap.md` §4 Day 2 | PM + SP |
| Day 28 | Full structured review against **OWASP Top 10 for LLM Applications 2025** | BE |
| Before each corpus widening | Re-run the permission audit for the new sources. **This is not optional and it is not a formality** | PM + SP |
| Quarterly (Phase 2+) | ACL reconciliation, injection-canary refresh, backup-restore drill | FS |

### 10.2 Standing controls

| Control | Implementation | Verified by |
|---|---|---|
| Permission in the predicate, never the prompt | `security/scope.py`, composed server-side from the authenticated principal | §7.1, plus an `EXPLAIN`-plan assertion over the retriever registry |
| Fail closed | Empty ACL ⇒ invisible to everyone including admins; ingestion failure ⇒ not indexed | Fail-closed test from Day 2 |
| Untrusted content | All ingested bytes are untrusted; passed as delimited data, never as instructions; **"public channel" is not "trusted content"** | Injection canaries |
| Blast-radius limitation | LLM map-reduce isolation — one constrained sub-agent per document, structured output only, containing a poisoned document to its own sandbox | Canary asserts null cross-document effect |
| Egress control | Synthesis node has no tools and no network; CSP blocks external images and scripts; internal-link allowlist | Egress-attempt test expects failure |
| No markdown-image rendering | The documented exfiltration path is an injected image tag pointing at an attacker server with data in the query string, auto-rendered by the UI. Google's fix for the same class was to stop rendering image tags entirely | CSP test |
| Audit | Identity, QuerySpec, scope applied, records touched, answer hash — insert-only | Audit-completeness check |
| PII / DPDP | Detection at ingestion, configurable redaction, erasure propagating to chunks **and vectors** | Erasure test asserts the vector row is gone |

### 10.3 The honest position, stated in the report and here

Think9 Brain has two legs of the lethal trifecta by construction — private data access and
untrusted content exposure — so its security posture reduces largely to rigorously controlling
the third: egress. **Prompt injection is not solved.** Published containment work reports
model-layer defence degrading from roughly 0.1% single-attempt attack success to 5–6% after 100
adaptive attempts, with the explicit statement that *"protection in the model layer will never be
100% effective, which is why it can't stand alone."* The provable-defence alternative has a
measured cost: CaMeL solves 77% of AgentDojo tasks with provable security versus 84% undefended.
We limit blast radius. We do not claim immunity, and any document that does should be corrected.

### 10.4 Runbooks

One per alert, in `docs/runbooks/`, each with symptom, immediate action, diagnosis, and
resolution. Written when the alert is created, not after it first fires.

| Runbook | Immediate action |
|---|---|
| `permission-test-failure.md` | Revert the offending merge. Do not diagnose on `main` |
| `suspected-leak-in-production.md` | Disable the affected retriever via the registry (a scope-scoped kill switch, not a flag that disables the check), notify SP and legal, preserve the audit log |
| `bad-extraction-batch.md` | §11.3 — retract by closing `recorded_range`. **Never `DELETE`** |
| `ratification-queue-stalled.md` | Notify the accountable owner per §3, escalate to SP after the SLA |
| `provider-outage.md` | Fall back to `LLM_MODE=offline` for read paths; pause the extraction batch job |
| `index-drift.md` | Mixed embedding versions detected at startup; rebuild affected rows, do not serve mixed |

---

## 11. Release and rollback

### 11.1 Release process

| Step | Action | Gate |
|---|---|---|
| 1 | Merge to `main` | All required checks green, including §7.1 |
| 2 | Auto-deploy to staging, run migrations, smoke test | Auto-rollback on smoke failure |
| 3 | Nightly full eval on staging | Reviewed each morning against the committed baseline |
| 4 | Tag `vX.Y.Z` with the eval report attached to the release | No tag without an attached eval report |
| 5 | Promote the **same image** to production | Immutable artifact; staging and production never build separately |
| 6 | Post-deploy smoke + permission spot-check against production fixtures | Auto-rollback on failure |
| 7 | Watch the four dashboards from §9.1 for one business day | Named on-call for that window |

Deployment style: blue/green at the application tier, because the application is stateless. The
database is not blue/green, which is precisely why §11.2 exists.

### 11.2 Three independent rollback axes

Rolling back "the release" is not one action. Conflating these is how a bad deploy becomes a bad
week.

| Axis | Mechanism | Constraint |
|---|---|---|
| **Application code** | Redeploy the previous image. Blue/green, seconds | Must be safe against the current schema — hence forward-only, backward-compatible migrations |
| **Schema** | Forward-only. A bad migration is fixed by a new migration, never by a down-migration in production | Every migration is additive first: add column → dual-write → backfill → switch reads → drop in a *later* release. A rollback of code must never require a rollback of schema |
| **Decision memory (data)** | **Append-only and bitemporal. Retraction closes `recorded_range`. Never `DELETE`.** | §11.3 |
| **Index / embeddings** | Embedding model and version are on every vector row. Rebuild affected rows; the startup check refuses to serve a mixed-version index | Never an in-place mutation of the live index |
| **Prompts** | Versioned files; revert the file, re-run eval | A prompt revert requires an eval run, same as a prompt change |

### 11.3 Rolling back a bad extraction batch

This is the case that matters most, because extraction is the highest-risk component and it
writes to the system's memory.

**The rule: a bad extraction batch is rolled back by closing `recorded_range`. Never by
`DELETE`.**

**Why deleting is wrong — four independent reasons, any one of which is sufficient:**

1. **It destroys the product.** The record-time axis exists so the system can answer *"what did
   Think9 believe on date D?"* If a bad batch is deleted, the honest answer to "what did the
   system show us last Tuesday?" becomes unavailable, and the incident review — the exact moment
   the capability is most valuable — cannot be conducted. A memory system that edits its own
   history to look better is not a memory system.
2. **It breaks provenance.** Answers already returned cite evidence and decision IDs, and those
   citations are recorded in `query_audit`. Deleting the rows turns every historical citation into
   a dangling reference. Provenance that can evaporate is not provenance.
3. **Postgres gives us nothing here, so we must not squander it.** Postgres supports application
   time natively but **system time is not supported natively** — the documentation states it
   *"can be emulated using triggers or external extensions."* The transaction-time axis is ours to
   build and maintain. It is the one temporal guarantee that exists only because we chose to
   maintain it, and a `DELETE` silently discards it.
4. **It is unauditable.** A closed `recorded_range` records *that* a retraction happened, *when*,
   *by whom*, and *why*. A `DELETE` records nothing, and "we removed some rows on Tuesday" is not
   an audit trail.

**The mechanism.** Every extracted record carries `extraction_batch_id`. Retraction closes the
open record-time range for that batch in one transaction:

```sql
-- scripts/retract_batch.py  --  Retract extraction batch :batch_id.
-- Closes the record-time range. Does not touch valid time: the world did not change,
-- only what Think9 believed about it.
BEGIN;

INSERT INTO retraction_log (batch_id, retracted_at, retracted_by, reason)
VALUES (:batch_id, now(), :actor, :reason);

UPDATE decision
   SET recorded_range = tstzrange(lower(recorded_range), now(), '[)')
 WHERE extraction_batch_id = :batch_id
   AND upper_inf(recorded_range);          -- only currently-believed rows

-- Fowler: bitemporal history alone isn't enough. Downstream effects computed from a
-- corrected value are not fixed by recording the correction. Supersession must cascade.
UPDATE generalized_learning
   SET status = 'requires_reratification'
 WHERE id IN (SELECT gl_id FROM decision_generalizes_to
               WHERE decision_id IN (SELECT decision_id FROM decision
                                      WHERE extraction_batch_id = :batch_id));

COMMIT;
```

**What this achieves:**

| Property | How |
|---|---|
| The bad records vanish from every current view | Read paths filter `recorded_range @> now()`. A closed range is excluded automatically. No read-path code changes |
| History is exactly preserved | `as_of(valid, recorded)` with a `recorded` before the retraction returns the pre-retraction picture, byte for byte |
| Valid time is untouched | The world did not change; only Think9's belief about it did. Editing valid time here would be a second falsification on top of the first |
| Downstream effects are handled, not merely annotated | Derived generalized learnings are re-queued for ratification rather than left standing on retracted evidence |
| The retraction is itself a record | `retraction_log` carries actor, reason, and timestamp |
| Re-extraction is clean | A corrected batch inserts new rows with a new `recorded_range` opening now. Both batches remain queryable on the record-time axis, which is how you prove the fix worked |

**Verification, required before any retraction is considered done:**

| Check | Assertion |
|---|---|
| Current view | Zero retracted records visible in any `now()` query, across all four retrievers |
| Historical view | `as_of` before the retraction timestamp reproduces the pre-retraction result set exactly |
| Ratified records untouched | Any record ratified to `active` before the retraction retains its status. **A human's ratification is never silently undone by a batch operation** — if a ratified record must be retracted, that is a separate, explicitly-approved action with the ratifier informed |
| Cascade | Every dependent generalized learning is in `requires_reratification` |
| Audit | `retraction_log` has one row with actor, reason, and batch ID |
| Rehearsal | This procedure is rehearsed on Day 29 against synthetic data, not first attempted during an incident |

### 11.4 What cannot be rolled back, and what we do instead

| Irreversible thing | Why | Compensating control |
|---|---|---|
| An answer a person already read and acted on | You cannot un-tell someone something | Citation-constrained synthesis and abstention keep the wrong-answer rate low; the audit log identifies exactly who saw what during a bad window, so notification is possible |
| A permission leak | The content has been disclosed | This is why §7.1 is a hard gate with zero tolerance. Prevention is the only control; there is no rollback |
| A ratifier's approval of a wrong record | It is a genuine human act and part of the record | Supersede it with a new record and a stated reason. **Never rewrite it.** This is the same discipline the product enforces on the business, applied to the business's use of the product |
| Embeddings sent to a third-party provider | The call happened | Offline mode is the default; provider mode is an explicit configuration with a documented data-handling posture |

---

## 12. Definition of done

A roadmap day is done when all of the following hold. Partial completion is tracked as partial,
never rounded up — the Day-16 gate depends on the honesty of the days before it.

| # | Criterion |
|---|---|
| 1 | The roadmap day's acceptance criteria are met, each with the evidence pasted in the PR |
| 2 | Tests exist at the right layer, including a security fixture if the change touches visibility |
| 3 | All required CI checks green, including the permission gate. No skips, no quarantine, no retries |
| 4 | Eval delta attached if the change touches retrieval, agents, prompts, or golden data |
| 5 | Rollback note written if the change touches the schema or the extraction pipeline |
| 6 | Documentation updated in the same PR — docs written at the end are docs written wrong |
| 7 | An ADR exists for anything expensive to reverse |
| 8 | Reviewed by the other engineer; `security/` changes are never self-merged |
| 9 | Deployed to staging and smoke-tested |
| 10 | Nothing claimed as working that has not been observed working. Captured real output, not described output |

---

## 13. What this plan assumes, stated so it can be challenged

| Assumption | If false | Detection |
|---|---|---|
| Two engineers are available full time for the full 30 working days | The plan slips roughly proportionally; the correct response is to cut corpus breadth, never to cut Gate A or Gate B | Daily deliverable checkoff |
| Named business ratifiers exist per domain and commit ~2 h/week before Day 1 | The system cannot reach `active` and the MVP cannot demonstrate its central control. **This is a go/no-go input, not a nice-to-have** | Named commitments confirmed before Day 1 |
| Source-system admin access for the Day-2 audit is granted in time | Corpus narrows to explicitly-nominated folders; the audit is recorded as *deferred with a named owner*, never as *done* | Blocked at end of Day 2; escalate same day |
| PG18 is available in every environment | The `WITHOUT OVERLAPS` guarantee moves into application logic, which is strictly worse and must be stated as such rather than quietly substituted | Day 4 constraint test |
| Synthetic data is acceptable for the MVP demonstration | If real data is required, the DPDP question moves onto the critical path and must be answered by counsel first | Sponsor confirmation at Day 3 |
| The corpus contains enough decisions to make extraction measurable | Gate B becomes unmeasurable and the honest answer is to say so rather than to report a percentage from a handful of records | Day 6 golden-set coverage count |
