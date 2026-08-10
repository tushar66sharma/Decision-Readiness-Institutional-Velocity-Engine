# 08 — 30-Day MVP Roadmap

**Document:** `08-30-day-roadmap.md`
**Companion:** `09-execution-plan.md` (how the team executes this)
**Design authority:** `docs/superpowers/specs/2026-08-09-think9-brain-design.md`
**Evidence authority:** `research/sources.md`

---

## 0. What 30 days actually buys

State this first, because everything below depends on it being believed.

**Thirty days produces a measurable MVP on a narrow corpus. It does not produce a production
system for 30 brands.** The difference is not effort, it is category:

| Dimension | What Day 30 delivers | What production requires |
|---|---|---|
| Corpus | 2 brands + portfolio-level policy, one bounded date range, 3 source types | 30+ brands, all history, 8–12 source types |
| Connectors | Batch file drop + one read-only Slack export | Live incremental sync, change-data-capture, backfill/reconcile |
| ACLs | Snapshot imported once, tested | Continuous sync, group-membership drift handling, the Zanzibar "new enemy" case |
| Identity | Seeded users, header-asserted principal behind a reverse proxy | SSO/OIDC, SCIM group provisioning, session management |
| Extraction | Gated at a pre-committed precision floor on a golden set | Sustained precision across domains with drift monitoring |
| Ratification | Working queue, one ratifier per domain, small volume | Ratification SLA, escalation, backlog burn-down, staffing model |
| Scale | Single Postgres, single app process | HA, connection pooling, index maintenance, backup/restore drills |
| Legal | Synthetic data only | DPDP counsel sign-off on employment-purpose basis for ingesting employee communications |

The MVP's job is to **retire risk, not to serve traffic**. Specifically it must answer four
questions with evidence rather than opinion:

1. Can decisions be extracted from artifacts Think9 already produces at a precision a human
   will tolerate reviewing?
2. Does a named human actually ratify them, week after week, without an engineer nagging?
3. Does hybrid retrieval under a permission predicate return the *authoritative-as-of* record
   rather than the *most-similar* record?
4. Does a cross-brand precedent, surfaced with a context-difference panel, change what a brand
   lead does — or is it interesting-but-ignored?

Questions 1 and 2 are the ones that kill this class of system. Question 3 is engineering.
Question 4 is the commercial thesis. The roadmap front-loads 1 and 3 because they are
falsifiable fastest.

---

## 1. Team and capacity

| Role | Code | Allocation | Owns |
|---|---|---|---|
| Senior backend / AI engineer | **BE** | Full time | Schema, bitemporal layer, retrieval, extraction, orchestrator, evals |
| Full-stack engineer | **FS** | Full time | Ingestion plumbing, API surface, frontend, ratification UI, CI, deploy |
| PM / domain owner | **PM** | ~50% | Problem validation, corpus selection, golden set labelling, ratifier wrangling, demo narrative |
| Business ratifier (named) | **BR** | ~2 h/week | Ratifies decision records into `active`. Not an engineering role. See RACI in `09-execution-plan.md` §3 |

**Capacity budget.** "Day N" means **working day N**, so Day 30 is roughly six calendar weeks
out. Total engineering capacity is about **75 engineer-days** (30 BE + 30 FS + 15 PM), minus
an honest overhead allowance:

| Draw on capacity | Engineer-days | Note |
|---|---|---|
| Environment setup, tooling, CI construction | ~4 | Day 1–4, mostly FS |
| Meetings, demos, review, context-switching | ~7 | ~10%; assuming less is how plans slip |
| Golden-set labelling | ~5 | PM-led, but BE must adjudicate ambiguous cases |
| Unplanned (the thing you find on Day 12) | ~8 | Reserve. If untouched by Day 22, spend it on eval breadth |
| **Net build capacity** | **~51** | This is the real number the plan is sized against |

Three people cannot build connectors, an identity system, a graph database, and a UI in six
weeks. The plan therefore **buys or defers the retrieval substrate** (per the build-vs-buy
position in the design spec: the connector/ACL-sync/crawl layer is the unglamorous 70% and
should be bought or adopted, not built) and **builds only the differentiator**: extraction,
ratification, the bitemporal supersession layer, and the cross-brand transfer boundary.

---

## 2. MVP scope

### In scope

| # | Capability | Proof it works |
|---|---|---|
| S1 | Bitemporal decision store: valid-time + record-time, supersession, amendment | `as_of` query returns the then-authoritative record; supersession chain traversable |
| S2 | Hybrid retrieval: lexical (Postgres FTS) + dense (pgvector) + structured lookup, fused with RRF, all pre-filtered by permission and time **inside** each retriever's SQL | Golden-set retrieval metrics; exact-token queries (supplier code, clause ref) recovered by the lexical channel |
| S3 | Permission enforcement as a query predicate, fail-closed | Automated leakage test: restricted record invisible to unauthorized principal, visible to authorized one |
| S4 | Decision extraction agent producing `provisional` records with provenance | Extraction precision/recall on golden set, above the Day-16 gate |
| S5 | Human ratification queue; nothing reaches `active` without a named approver | Ratification audit trail; zero `active` records with a null approver, enforced by constraint |
| S6 | Temporal validation node: authority resolved deterministically, not by the model | Temporal-correctness metric; predecessors surfaced as a flag, never handed to the model alongside the successor |
| S7 | Contradiction detection: deterministic candidate pairing, LLM assessment, human adjudication | The seeded `dec_005` / `dec_004` conflict is flagged, not adjudicated, by the system |
| S8 | Cross-brand generalized learning with a context-difference panel and evidence-strength grading | `gl_001` surfaced to another brand with its `conditions_under_which_it_may_not_hold` and `what_did_NOT_transfer` |
| S9 | Citation-constrained synthesis with first-class abstention | Uncited assertions suppressed; below-evidence-floor queries produce "I don't have enough evidence, here is who would know" |
| S10 | Evaluation harness runnable in CI, with hard gates | `make eval` reproduces every number in the report |
| S11 | Audit log: identity, scope applied, records touched, answer returned | Immutable, queryable, covers 100% of query paths |

### Explicitly out of scope for the MVP

Listed with the reason, because an unexplained exclusion reads as an oversight.

| Excluded | Why | When it returns |
|---|---|---|
| Live connectors (Slack, Drive, Notion, Gmail) | Connector maintenance is a permanent tax, not a 30-day task. Batch export proves the pipeline; live sync proves nothing new about the thesis | Phase 2 — buy, don't build |
| SSO / OIDC / SCIM | Identity is solved commercially. Building it consumes the FS engineer for a week and de-risks nothing | Phase 2, week 1 |
| Continuous ACL re-sync and the "new enemy" problem | Requires a live source system to sync from | Phase 2, alongside connectors |
| Reranking (cross-encoder) | Per the staged-cost decomposition in `research/sources.md` §3: the lexical channel buys tail robustness at near-zero marginal query cost; reranking buys head precision but adds latency and spend. Wrong order to spend in first | Phase 2, gated on a measured recall ceiling |
| True BM25 (`pg_textsearch`) | Postgres FTS `ts_rank` is cover-density ranking — no IDF, no TF saturation, no length normalization. Adequate for MVP; not adequate long-term. Adding an extension on day 8 adds an ops dependency mid-build | Phase 2 |
| Knowledge graph database | Traversals required (supersession chain, evidence fan-out, 2-hop precedent) are shallow and bounded; `WITH RECURSIVE` solves them. GraphRAG-Bench reports graph RAG frequently underperforms vanilla RAG on real-world tasks; Microsoft's own LazyGraphRAG work concedes eager graph indexing was economically hard to justify | Phase 3, gated on traversal depth actually growing |
| Multi-tenancy / horizontal scale | Single Postgres is not the bottleneck at MVP corpus size, and premature sharding is unrecoverable design debt | Phase 3 |
| Fine-tuning / custom embeddings | No labelled data exists on day one. Fine-tuning before you have an eval set is guessing with extra steps | Phase 3, if evals justify it |
| Outcome backfill automation | `actual_outcome` is the learning loop, but it needs a business ritual (an AAR cadence) before it needs software | Phase 2 |
| Write-back into source systems | Every write-back is a blast-radius expansion for prompt injection. Read-only is the correct MVP posture | Phase 3, behind capability-scoped controls |
| Mobile / native apps | Responsive web is sufficient | Not planned |

---

## 3. The two hard gates

These are pre-committed stop rules. They are written down now, before the data exists, so
they cannot be renegotiated under deadline pressure on Day 26. That is their entire purpose.

### Gate A — Permission leakage (Day 10 onward, every CI run)

**Threshold: zero. Not "low". Zero.** One restricted record reaching an unauthorized
principal in any test fixture hard-fails the build. There is no percentage, no trend line, no
"acceptable for MVP". Filter-string trimming is a convention, not a security boundary
(Azure AI Search documents this explicitly: *"the principal is just a string used in a filter
expression"*) — so the predicate is constructed server-side from the authenticated principal
and is never accepted from the client. Mechanics in `09-execution-plan.md` §7.

### Gate B — Extraction precision (Day 16, and re-run before any corpus widening)

**If decision-extraction precision on the golden set is below ~70%, do not widen the corpus.
Fix extraction first.**

Why this gate exists and why it is placed where it is:

- Below roughly this level, a reviewer reading the ratification queue spends more effort
  rejecting garbage than the record is worth. Ratification stops. Without ratification nothing
  reaches `active`, and the system degrades into exactly the document graveyard that
  `research/sources.md` §2 identifies as the historical failure mode of knowledge management.
- The failure compounds: a low-precision queue trains the ratifier to skim, which lets a wrong
  record through, which produces a confidently-wrong answer, which costs the system its
  credibility permanently. Trust is not a metric that recovers.
- Widening the corpus *raises* apparent recall while precision is still bad, which is why the
  gate must block corpus growth specifically. More documents is the tempting move and the
  wrong one.

**Honesty about the number.** 70% is an engineering judgment, not an empirical threshold from
any source we verified. It is chosen because it is the level at which review-and-correct is
plausibly cheaper than write-from-scratch for the reviewer. Think9 should re-derive it from
observed ratifier throughput after four weeks of real use and replace it. What matters is that
*a* pre-committed floor exists and is enforced in CI.

**Measurement definition (fixed on Day 3, not negotiated on Day 16):**

| Term | Definition |
|---|---|
| Unit | One extracted `DecisionRecord` candidate |
| True positive | The golden set contains a decision at this location, and the extracted `decision` + `problem` fields are judged semantically equivalent by a human adjudicator |
| False positive | An extracted record where the golden set has no decision, **or** where `decision`/`problem` misstate what was decided |
| Precision | TP / (TP + FP) |
| Field-level precision | Reported separately for `rationale`, `alternatives`, `assumptions`, `approver_id`. **Reported, not gated** — a record with a right decision and a thin rationale is still useful; a record with a wrong decision is poison |
| Recall | Reported and tracked, **not gated at Day 16**. A missed decision is a gap; a fabricated decision is a lie. Asymmetric cost, asymmetric gate |

**If the gate fails on Day 16:** Days 17–19 are reallocated to extraction (prompt
restructuring, LLM map-reduce isolation per document, tighter structured output schema,
splitting extraction into detect-then-populate), the corpus stays frozen, and Days 20–21
compress. The demo then shows a smaller corpus honestly rather than a larger corpus that
lies. This branch is planned, not improvised.

---

## 4. Days 1–3 — Validation, architecture, metrics, and the permission audit

---

### Day 1 — Problem validation against reality, not against the deck

**Objective.** Replace assumed pain with recorded incidents. Establish that the bottleneck is
context reconstruction, not document access — or discover that it isn't, on Day 1 rather than
Day 30.

**Tasks**

- PM runs six structured interviews: two brand leads (one established brand, one launched
  within 90 days), one sourcing owner, one legal owner, one growth owner, one recent joiner
  (<60 days tenure — the "no institutional context by construction" persona).
- Interview protocol is incident-based, not opinion-based. For each participant, elicit **three
  concrete instances** in the last quarter of: a question re-researched from scratch, a decision
  whose rationale nobody could reconstruct, or a reversal nobody could explain. Capture: the
  question, who was asked, elapsed time to answer, whether the answer was found, and where the
  answer turned out to live.
- Classify each incident: **(a) access problem** — the artifact existed and was findable, the
  person didn't know it existed; **(b) reconstruction problem** — the artifact existed but the
  reasoning wasn't in it; **(c) memory problem** — nobody recorded it anywhere.
- BE + FS: repo bootstrap, Docker Compose (PostgreSQL 18 + pgvector), pre-commit hooks, CI
  skeleton that runs lint + an empty test suite green.

**Deliverables**

- `research/problem-validation.md` — ≥18 incidents, each classified (a)/(b)/(c), each with the
  four captured facts, all anonymized.
- Running `docker compose up` producing an empty schema and a green CI run.

**Dependencies.** Interview access to six named people, booked before Day 1. This is the single
most common slip in this plan; PM must have the calendar holds before the sprint starts.

**Acceptance criteria**

- ≥18 incidents recorded, ≥15 with all four facts captured.
- Class (b) + (c) ≥ 60% of incidents. **If class (a) dominates, the thesis is wrong for Think9
  and the correct recommendation is to buy Glean and stop.** Say so in the Day 3 review rather
  than building the thing anyway. Documenting this branch is what makes the recommendation
  credible.
- CI green on an empty suite.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Interviewees give abstract complaints instead of incidents | Protocol forces "name three specific times in the last quarter"; PM re-prompts to specificity and does not record generalities | Count of incidents with all four facts captured < 15 at end of day |
| Access problem dominates — thesis falsified | Report it. This is a successful Day 1, not a failed one. Pivot recommendation to buy-the-substrate | The (a)/(b)/(c) classification tally |
| Sample skews to people who already like the idea | PM includes one known skeptic and one person outside the sponsoring function | Review participant list against org chart before Day 1 |

---

### Day 2 — Permission-hygiene audit (before any ingestion, not after)

**Objective.** Establish, before a single document is indexed, what would become findable that
is currently protected only by being hard to find.

**Why this is Day 2 and not Day 20.** Microsoft ships an official deployment blueprint for
M365 Copilot whose **first pillar is "Remediate oversharing"** (`research/sources.md` §5,
FACT, primary vendor documentation). The mechanism matters more than any statistic, and the
mechanism is this: **Copilot does not bypass permissions — it respects them exactly, and that
is the problem.** Legacy over-permissioning was previously protected only by the difficulty of
*finding* a document. Semantic retrieval removes that friction. Security through obscurity was
load-bearing, and AI retrieval removes it.

There is no incident to cite here and we do not imply one. The argument is mechanical and it
does not need a statistic: the vendor with the largest enterprise AI deployment in the world
publishes a dedicated remediation programme for this exact failure mode, as pillar one, before
deployment. Think9 budgets the same phase, before go-live, not after.

**Tasks**

- Enumerate every candidate source in the MVP corpus scope and, for each, resolve the effective
  reader set. Not the *intended* reader set — the effective one, computed from group membership.
- Flag, in priority order: (1) anything shared to "everyone in the workspace" or an equivalent
  org-wide group; (2) anything shared by open link; (3) public Slack channels containing
  material that the owner assumes is private — **"public channel" is not "trusted content"**;
  (4) folders whose ACL is inherited from a parent nobody has reviewed; (5) content whose owner
  has left the company.
- For each flagged item, record: item, owner, effective reader count, sensitivity judgment,
  and a **disposition** — `remediate-before-ingest`, `exclude-from-MVP-corpus`, or
  `accept-with-owner-signoff`.
- Establish the **fail-closed default**, copying the Elastic connector semantics: *"If the
  access control field is present but empty, no identities will have access and the document
  will be effectively invisible."* Ingestion failure means the content is not indexed. Absence
  of an ACL is never treated as public.
- Record the chunk-level ACL requirement as a design constraint now, because it is where
  home-grown RAG systems leak: Microsoft states plainly that if a skillset chunks documents,
  **ACL fields must be moved to the index projections**, or chunk-level references are not
  filtered. Chunking silently drops ACLs unless every chunk row carries them.

**Deliverables**

- `10-security-model.md` §"Pre-ingestion permission audit" — the flagged inventory with
  dispositions.
- A signed statement from the source-system owner that `remediate-before-ingest` items are
  either fixed or excluded. Named signature, not a Slack thumbs-up.
- ACL normalization design: `acl_entries` table shape, group-based (never user-enumerated —
  Vertex AI Search's hard limit of 3,000 readers per document is a useful forcing function for
  the right pattern regardless of platform).

**Dependencies.** Admin read access to the source systems' sharing reports. If Think9 IT cannot
grant this in time, the corpus is restricted to explicitly-nominated folders and the audit is
recorded as *deferred with named owner and date* — never as *done*.

**Acceptance criteria**

- 100% of MVP-corpus sources have an effective-reader-set determination.
- Zero items enter the corpus with disposition unset. An unset disposition is a build blocker.
- The fail-closed default is expressed as a **failing test before it is implemented**: an
  evidence unit with an empty ACL array returns to nobody, including an admin.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Audit reveals more remediation than fits in 30 days | Narrow the corpus rather than skip the audit. A narrow clean corpus is an MVP; a wide dirty one is an incident | Count of `remediate-before-ingest` items exceeding what the owner will fix in the window |
| Source-system admin access not granted in time | Fall back to nominated-folders-only scope; record the audit as deferred with a named owner | Blocked at end of Day 2; escalate to sponsor same day |
| Team treats this as paperwork and rushes it | Gate A (permission leakage) is wired into CI on Day 10 and will fail loudly against a dirty corpus | Gate A failures traced to ACL data quality rather than code |
| Effective reader set computed from stale group membership | Snapshot group membership on the same day as the ACL snapshot; record the snapshot timestamp on every row | ACL snapshot timestamp older than group snapshot timestamp |

---

### Day 3 — Architecture lock, success metrics, data-source selection, gates ratified

**Objective.** Freeze the decisions that are expensive to reverse; leave everything else open.

**Tasks**

- Write the ADRs that must not be reopened mid-build. Each in the Nygard shape
  (Title / Context / Decision / Status / Consequences), stored in the repo, not a wiki
  (Thoughtworks Technology Radar puts lightweight ADRs at **Adopt**, specifically because
  records in source control stay in sync with the code):
  - **ADR-001 Postgres as single source of truth.** Consequence: Graphiti is evaluated and
    declined for the MVP despite being the closest off-the-shelf match for the temporal layer,
    because it backs onto Neo4j/FalkorDB/Neptune and **not Postgres** — adopting it splits the
    source of truth across two consistency domains and forfeits PG18's `WITHOUT OVERLAPS`. Its
    four-timestamp edge model remains the design template.
  - **ADR-002 Bitemporal representation.** Valid time via a range column with PG18
    `WITHOUT OVERLAPS`; **transaction time built by us**, because Postgres does not support
    system-versioned tables natively — the docs say it *"can be emulated using triggers or
    external extensions."* Any proposal claiming "Postgres does bitemporal out of the box" is
    wrong, and we say so rather than papering over it.
  - **ADR-003 Hand-rolled state machine, no agent framework.** Eight nodes, one conditional
    branch, a known DAG. Written so migration to a framework is mechanical.
  - **ADR-004 Deterministic/LLM boundary.** The table from the design spec §3, ratified as
    binding. Using an LLM where deterministic code is correct is an architectural error.
  - **ADR-005 RRF with k as a tunable parameter.** Cormack et al. state verbatim that
    *"k = 60 was fixed during a pilot investigation and not altered during subsequent
    validation,"* and their own sensitivity table peaks at k=80. k=60 is a pilot-study artifact,
    not a constant. We expose it as config and tune it on our own golden set.
  - **ADR-006 Corpus scope for the MVP** (below).
  - **ADR-007 Egress posture.** No auto-rendered markdown images or links in the UI; synthesis
    node has no tool access and no network egress.
- Select data sources. Selection criteria, applied in this order: (1) passes the Day 2
  permission audit; (2) high decision density per document; (3) obtainable as a batch export
  without building a connector; (4) covers at least one full supersession chain and one
  cross-brand transfer. Chosen scope: **two brands plus portfolio-level policy**, three source
  types (meeting notes / memos, a Slack channel export, decision memos and legal guidance),
  bounded to a date range that contains a known reversal.
- Define success metrics and **measure the Day-3 baseline** for the human ones. No target is
  stated as an improvement percentage, because no baseline has been measured before today and
  inventing one would be fabrication.

  | Metric | Type | Instrument | Target |
  |---|---|---|---|
  | Permission leakage | Hard gate | CI fixture matrix | **0**, always |
  | Extraction precision (golden set) | Hard gate | `make eval` | **≥ ~70%** at Day 16 |
  | Temporal correctness | Gate | `as_of` golden queries | 100% on the seeded chain; any miss is a bug, not a metric |
  | Citation coverage | Gate | Synthesis output parse | 100% of assertions carry a resolvable evidence ID |
  | Recall@10, Precision@5, MRR | Tracked | Golden set | Baselined Day 14, monitored for regression |
  | Contradiction detection | Tracked | Seeded conflicts | Seeded conflicts flagged; false-flag rate reported |
  | Abstention correctness | Tracked | Unanswerable-query set | System abstains rather than fabricating |
  | Ratification throughput | Business | Queue telemetry | Baselined Day 21; the leading indicator of Phase-2 viability |
  | Time-to-answer for the Day-1 incidents | Business | Replay Day-1 incidents as queries | Baseline is the Day-1 recorded elapsed time; measured, never modelled |

- Ratify Gate A and Gate B in writing, with the escalation branch for Gate B failure.
- Write the ROI *model* with named variables and leave them unpopulated. Think9 fills them from
  its own baseline. We do not use the "2.5 hours per day searching" figure — it traces to a
  broken citation chain (IDC 2001 → a 1998 conference presentation that does not contain the
  claim), and IDC's own later research contradicts it. A proposal that repeats a broken
  statistic invites a reviewer to discount everything else in it.

**Deliverables**

- `docs/adr/ADR-001..007.md`, status Accepted.
- `08-30-day-roadmap.md` metric table populated with Day-3 baselines where measurable.
- `research/roi-model.md` — arithmetic with named, unpopulated variables.
- Corpus manifest: exact file list, date range, expected decision count.

**Dependencies.** Day 1 validation output; Day 2 audit dispositions.

**Acceptance criteria**

- Every ADR has a named author and a Consequences section that states what becomes hard.
- Corpus manifest contains at least one full supersession chain, one cross-brand transferable
  learning, one genuine contradiction, and one permission-restricted record.
- Gate thresholds are committed to the repo. Changing them later requires an ADR superseding
  this one — the same discipline the product itself enforces.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Architecture debated all day, nothing frozen | Timebox to one 90-minute session using the AWS ADR pattern: **10–15 minute silent read**, then decision. Unresolved items become explicit `Proposed` ADRs with a decision date, not open debate | No `Accepted` ADRs by 15:00 |
| Metrics chosen because they are easy to move | Every metric maps to a claim in the final report; a metric with no claim behind it is deleted | Metric table review: any row without a corresponding report claim |
| Corpus chosen for convenience, missing the seeded phenomena | Manifest acceptance criteria above are checked mechanically, not by assertion | Manifest check script fails |
| PG18 `WITHOUT OVERLAPS` behaves differently than documented | Prove it Day 4 with a failing-then-passing test against the real engine, before building on it | Day 4 constraint test |

---

## 5. Days 4–7 — Data model, schema, sample data, first ingestion

---

### Day 4 — Decision schema and the bitemporal core

**Objective.** Get the hardest, least reversible piece right: the temporal model.

**Tasks**

- DDL for `decision` per the design spec §4.1. Ranges rather than loose timestamps:
  - `valid_range tstzrange NOT NULL` — actual time, `[)` semantics.
  - `recorded_range tstzrange NOT NULL DEFAULT tstzrange(now(), NULL)` — record time, **ours to
    maintain**; Postgres gives us nothing here.
  - `PRIMARY KEY (decision_key, valid_range WITHOUT OVERLAPS)` on the authoritative projection,
    so "no two authoritative decisions for the same scope may overlap in valid time" is a
    **database constraint**, not application logic.
- Adopt PROV-O naming for lineage rather than inventing vocabulary: `supersedes` carries
  `prov:wasRevisionOf` semantics. Model `supersedes` and `amends` as **separate relations**,
  not one boolean — the ADR community's distinction is load-bearing: supersession makes the
  predecessor non-authoritative; amendment leaves it authoritative and refines it. The seed data
  already relies on this.
- Encode the immutability rule as constraints, not convention: semantic change writes a **new**
  row that supersedes the prior one. Only `actual_outcome`, `status`, and `superseded_by` may be
  mutated in place, each mutation journaled to `decision_journal`.
- `authoritative` is **derived, never stored**: a decision is authoritative at (valid V,
  recorded R) iff its ranges contain V and R and no `wasRevisionOf` successor is itself
  authoritative at (V, R). Implement as a view plus a function; storing it guarantees it drifts.
- Write the temporal test suite **first**, red before green: overlapping-authoritative rejection,
  as-of-past resolution, as-of-past-as-known-then (both axes), amendment-does-not-deauthorize,
  supersession-chain depth ≥ 2.

**Deliverables.** `db/init/001_decision.sql`, `002_temporal_constraints.sql`,
`tests/test_temporal.py` (red, then green).

**Dependencies.** ADR-002. PG18 available in Compose.

**Acceptance criteria**

- Inserting two overlapping authoritative decisions for the same scope raises a constraint
  violation. This is proven by a test that asserts the exception, not by reading docs.
- `as_of(valid, recorded)` returns the correct record for all five seeded temporal fixtures.
- Attempting to `UPDATE` a semantic field raises a trigger error naming the correct procedure.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| PG18 temporal FKs support only `NO ACTION` — cascade behaviour must be application-side | Documented in ADR-002 with the cascade implemented explicitly and tested; do not assume DB cascade | FK cascade test |
| Bitemporal fields present but no query layer filters on both axes — Zep's own post noted point-in-time query support was not yet implemented, which makes the fields worthless | Query layer built Day 12 and gated by Day-14 evals; the fields are not "done" until a query uses them | Temporal-correctness metric stuck at zero |
| Fowler's warning: bitemporal history alone isn't enough — downstream effects computed from a corrected value are not fixed by recording the correction | Supersession **cascades** to dependent generalized learnings and re-queues them for ratification (Day 20) | Test: superseding a source decision flags its derived `GeneralizedLearning` |
| Team over-models on Day 4 and ships nothing | Only `decision` and its constraints today; supporting entities are Day 5 | End-of-day check: does the temporal suite run? |

---

### Day 5 — Supporting entities, evidence units, ACL denormalization

**Objective.** Everything a decision points at, plus the security spine.

**Tasks**

- `brand`, `person`, `team`, `document`, `evidence_unit`, `policy`, `supplier`, `product`,
  `generalized_learning`, and the edge tables (`decision_evidence`, `decision_supersedes`,
  `decision_conflicts`, `decision_generalizes_to`).
- `evidence_unit` carries **source coordinates** — document ID, character or line offsets,
  section heading — so a citation resolves to a highlightable span, not a whole document. A
  citation you cannot click into is not provenance, it is a footnote.
- `acl_entries` normalized from source-system ACLs, then **denormalized onto every evidence unit
  and every decision record**. This is the chunk-level ACL propagation flagged on Day 2. A
  `NOT NULL` constraint on the denormalized ACL column makes "forgot to propagate" a write-time
  failure rather than a read-time leak.
- `sensitivity` enum (`public_internal`, `brand_confidential`, `restricted`) as a second,
  independent axis. ACL says *who*; sensitivity says *what class of handling*. Cross-brand
  generalization reads sensitivity, not ACLs.
- Audit tables: `query_audit` (identity, QuerySpec, scope predicate applied, record IDs touched,
  answer hash, timestamp) and `decision_journal`.

**Deliverables.** `db/init/003_entities.sql`, `004_acl.sql`, `005_audit.sql`; ER diagram
regenerated into `diagrams/decision-memory.mmd`.

**Dependencies.** Day 4 schema; Day 2 ACL normalization design.

**Acceptance criteria**

- Every evidence unit row has a non-empty ACL array or the insert fails.
- The empty-ACL fail-closed test from Day 2 now passes against real tables.
- Citation round-trip: given an evidence ID, the API returns document + exact span.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| ACL denormalization drifts from `acl_entries` | Single write path through one function; a reconciliation query runs in CI comparing normalized vs denormalized | Reconciliation test in nightly CI |
| Evidence units too coarse — citation points at a whole document | Chunk on semantic boundaries with a max size; test asserts median span is a paragraph, not a page | Citation-span length distribution in eval output |
| Sensitivity conflated with ACL, breaking cross-brand transfer | Two independent columns, and a test that a `brand_confidential` record can produce a `public_internal` generalization while its own ACL is unchanged | Cross-brand test on Day 20 |

---

### Day 6 — Golden set and corpus labelling

**Objective.** Build the measuring instrument before building the thing being measured. This is
the day that most teams skip and then spend the rest of the project arguing about whether the
system is good.

**Tasks**

- PM + BE label the corpus by hand: for each source document, mark every decision present, with
  `problem`, `decision`, `approver`, and the evidence span. **This is the ground truth for
  Gate B and it must be produced before the extractor exists**, otherwise it becomes a rubber
  stamp of whatever the extractor happened to output.
- Build the query golden set, ~40 questions across five classes, each with expected evidence
  IDs and an expected behaviour:
  - reconstruction ("why did we stop using Supplier X?")
  - precedent ("has another brand solved this?")
  - temporal ("is that decision still valid?" / "what did we believe in March?")
  - exact-token (supplier codes, SKU IDs, clause references like a regulation number) —
    deliberately over-weighted, because this is where dense-only retrieval fails hardest. The
    Azure AI Search comparison shows the *shape* of the failure: on keyword queries, pure vector
    scored **11.7 NDCG@3 against keyword's 79.2**. Dense retrieval does not degrade gracefully
    on identifiers; it fails confidently.
  - **unanswerable** — questions the corpus genuinely cannot answer. Correct behaviour is
    abstention. Without this class you cannot measure hallucination, only fluency.
- Permission fixture matrix: (principal × query) pairs with expected-visible and
  expected-invisible record sets, including the **negative control** — an authorized principal
  who *must* see the restricted record, so the leakage test cannot be passed by returning
  nothing.
- Two labellers on a 20% overlap sample; measure agreement and adjudicate disagreements into the
  labelling guide. A golden set produced by one person is one person's opinion.

**Deliverables.** `eval/golden/decisions.jsonl`, `eval/golden/queries.jsonl`,
`eval/golden/permissions.jsonl`, `eval/LABELLING-GUIDE.md`.

**Dependencies.** Day 3 corpus manifest.

**Acceptance criteria**

- ≥40 queries, all five classes represented, ≥6 unanswerable.
- Every query has expected evidence IDs resolvable against the loaded corpus.
- Inter-labeller agreement measured and reported, with disagreement categories written into the
  guide.
- Permission matrix includes at least one negative control per restricted record.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Golden set written to match what the system will plausibly do | Labelled before the extractor exists; PM (not BE) owns query authorship; queries drawn from the Day-1 incident log wherever possible | Provenance field on each query: which Day-1 incident it came from |
| Too small to distinguish signal from noise | Report metrics with the sample size attached, always. Never quote a percentage from n=40 without stating n=40 | Eval report format enforces n in every line |
| Labelling consumes two full days | Timebox to one day; if incomplete, narrow the corpus rather than extend the labelling | End-of-day coverage count |

---

### Day 7 — Ingestion v0

**Objective.** Corpus in, evidence units out, ACLs attached, provenance intact.

**Tasks**

- Adopt **Unstructured** (Apache-2.0) for parsing rather than writing parsers. There is zero
  reason to build document parsing in 2026.
- Pipeline: parse → normalize → segment into evidence units → attach source coordinates →
  attach ACLs → detect PII → persist. Each stage idempotent and independently re-runnable, keyed
  by content hash so re-ingestion does not duplicate.
- **Treat every ingested byte as untrusted.** Injection-pattern detection at ingestion flags
  documents for review rather than blocking silently. This is a tripwire, not a defence — the
  honest position, which the report states, is that prompt injection is not solved, so the
  architecture limits blast radius rather than claiming immunity. Simon Willison's framing is
  the cleanest available: guardrail vendors claiming ~95% detection are describing *"very much a
  failing grade"* for security.
- PII detection with configurable redaction, and a documented erasure path — DPDP erasure rights
  mean deletion must propagate to chunks **and vectors**, which is ruinously expensive to
  retrofit and cheap to design in now.
- Ingestion run report: documents in, units out, units rejected and why, ACL coverage
  percentage, PII hits, injection flags.

**Deliverables.** `backend/app/ingestion/`, `scripts/ingest.py`, first full corpus load,
`ingestion-report.json`.

**Dependencies.** Days 4–6.

**Acceptance criteria**

- 100% of manifest documents ingested or explicitly rejected with a logged reason. Silent drops
  are a failure.
- ACL coverage exactly 100%. Any unit without an ACL is rejected, not defaulted.
- Re-running ingestion produces zero duplicate units (content-hash idempotency test).
- Erasure path demonstrated: deleting one document removes its units **and** its vector rows,
  proven by a test that queries for the embedding afterwards.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Chunking drops ACLs — the single most common leak in home-grown RAG | ACL column `NOT NULL` on `evidence_unit`; Gate A tests at chunk level, not document level, from Day 10 | ACL coverage < 100% in the ingestion report |
| Parser mangles tables and structure in memos | Spot-check 10% of units against source by eye on Day 7; record a defect rate rather than assuming | Manual spot-check log |
| Ingestion becomes a week-long project | Batch file drop only. No connectors. Scope defended by ADR-006 | Day-7 end state: corpus loaded or not |
| Injection-flag noise floods the review queue | Flags route to a review list, never block ingestion; tune patterns after seeing volume, not before | Flag count relative to corpus size |

---

## 6. Days 8–14 — Hybrid retrieval and decision memory

---

### Day 8 — Dense retrieval

**Objective.** pgvector path working, with filters applied where they must be.

**Tasks**

- Embedding generation through the provider gateway; **record the embedding model and version on
  every vector row**. Without this, a model swap silently mixes incomparable vector spaces and
  the failure is invisible. Anthropic does not offer an embedding model and recommends Voyage AI;
  `voyage-4-nano` is Apache-2.0 open-weight, which keeps the offline path viable.
- HNSW index. Confront the documented post-filter pitfall head-on — pgvector's own docs:
  *"If a condition matches 10% of rows, with HNSW and default `hnsw.ef_search` of 40, only 4
  rows will match on average."* Mitigations applied and each measured on the golden set, not
  assumed: `hnsw.iterative_scan = relaxed_order`, B-tree indexes on the filter columns, partial
  indexes for the hot brand/sensitivity combinations.
- Permission and temporal predicates go **inside** the vector query, not after it. Naive
  post-filtering of ANN results silently destroys recall, and the destruction is invisible
  because the query still returns results.
- Deterministic offline embedding mode so tests are reproducible and the demo runs without
  network access or an API key.

**Deliverables.** `backend/app/retrieval/dense.py`, index DDL, `tests/test_dense_recall.py`.

**Dependencies.** Day 7 corpus.

**Acceptance criteria**

- Recall@10 measured on the golden set and recorded. It is a baseline, not a pass mark.
- Filtered vs unfiltered recall compared explicitly, quantifying the post-filter collapse on
  our own data. If `iterative_scan` does not close the gap, that is a finding to report.
- Offline mode produces byte-identical embeddings across runs.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Filtered ANN recall collapse | In-query predicates + `iterative_scan` + partial indexes; measured, not assumed | Filtered-vs-unfiltered recall delta in the eval report |
| Embedding model swap invalidates the index silently | Model + version on every row; a startup check refuses to serve mixed-version indexes | Startup assertion fails loudly |
| Dense-only results look convincing enough to skip lexical | Golden set is deliberately weighted with exact-token queries that dense retrieval fails; the failure is visible on Day 9 by construction | Exact-token query class metrics |

---

### Day 9 — Lexical retrieval

**Objective.** The channel that makes supplier codes, SKU IDs, and clause references findable.

**Tasks**

- `tsvector` columns with weighted fields — title and brand weighted above body, which is the
  cheap deterministic win BM25F formalizes for a corpus where title and brand carry enormous
  signal.
- **Call it what it is.** PostgreSQL FTS is *not* BM25: `ts_rank`/`ts_rank_cd` have no IDF, no
  term-frequency saturation, and no document-length normalization, and PostgreSQL's own docs
  concede *"it is impossible to produce a fair normalization."* We call this **cover-density
  ranking** in code comments, in the report, and in the metric names. Calling it "BM25-style"
  would be the kind of small dishonesty that costs a reviewer's trust on the large claims.
  `pg_textsearch` (TigerData, PostgreSQL licence, PG17/18) is the documented Phase-2 upgrade to
  real BM25; ParadeDB `pg_search` was evaluated and rejected on AGPLv3 licensing.
- Same permission and temporal predicates, inside the query.
- Alias/entity dictionary: supplier names, brand codenames, SKU aliases. Deterministic
  dictionary + fuzzy match first; LLM only on genuine ambiguity. Cheap path first is not a
  cost optimization, it is a testability requirement.

**Deliverables.** `backend/app/retrieval/lexical.py`, `data/aliases.yml`,
`tests/test_lexical_exact_token.py`.

**Dependencies.** Day 7.

**Acceptance criteria**

- Every exact-token query in the golden set retrieves its target in the top 10 via the lexical
  channel. If it does not, the alias dictionary is incomplete — a data fix, not a model fix.
- Field weighting demonstrably changes ranking on at least one golden query (proves it is wired,
  not decorative).

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Cover-density ranking underperforms on longer documents | Known limitation, documented, Phase-2 upgrade path named. Do not hide it behind a favourable metric | Per-query-class metrics with document length as a reported covariate |
| Alias dictionary becomes an unmaintained file | Ownership assigned to PM; unresolved-entity rate logged per query and reviewed weekly | Unresolved-entity counter in query telemetry |

---

### Day 10 — Structured retrieval, permission resolution, Gate A live

**Objective.** Direct decision lookup, and the security gate wired into CI.

**Tasks**

- Structured retriever: direct `DecisionRecord` lookup by entity, domain, brand, and date range.
  Many high-value queries are structured lookups wearing a natural-language costume, and running
  them through embeddings is slower and worse.
- Permission resolution node: principal → group membership → scope predicate, composed
  server-side. **Fail closed.** Never skipped, no bypass flag, not even for admin — an admin
  role is a wider scope, not an absent one.
- Push authorization into the retrieval predicate rather than post-filtering top-k. OpenFGA's
  `ListObjects` (the reverse query: *which* objects can this user see?) is the API shape that
  matters for RAG, because post-filtering both leaks via result counts and silently destroys
  recall.
- **Wire Gate A into CI today.** The permission fixture matrix from Day 6 runs on every push and
  hard-fails the build on any leak. Assertions at four layers — per-retriever candidates, fused
  set, final evidence set, rendered answer text and citations — so a leak cannot pass by being
  caught downstream. Details in `09-execution-plan.md` §7.

**Deliverables.** `backend/app/retrieval/structured.py`, `backend/app/security/scope.py`,
`.github/workflows/ci.yml` with the permission job marked required.

**Dependencies.** Days 5, 7.

**Acceptance criteria**

- Gate A green, including the negative control. A leakage suite that passes because it returns
  nothing is worse than no suite.
- Scope predicate appears in the `EXPLAIN` plan of every retriever query, asserted by a test
  that parses the plan. This makes "we forgot the filter on the new retriever" a build failure.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| A future retriever is added without the predicate | The `EXPLAIN`-plan assertion is generic over the retriever registry; a new retriever without a predicate fails immediately | CI |
| Group membership snapshot goes stale — the Zanzibar "new enemy" problem, where someone removed from an ACL still sees content added afterwards | Out of scope for MVP (no live sync), but documented as a Phase-2 requirement with the fixture already written and skipped | Skipped-test count reviewed at each phase gate |
| Admin bypass added "temporarily" for debugging | Prohibited by ADR-007; a test asserts no code path constructs an unscoped query | CI test over the query builder |

---

### Day 11 — Rank fusion

**Objective.** Combine three channels without pretending their scores are commensurable.

**Tasks**

- RRF in SQL: `RRFscore(d) = Σ 1/(k + r(d))`. Its real virtue is **score-scale independence** —
  cover-density ranks and cosine similarities are not on comparable scales, and adding them is
  simply wrong. It is also **unsupervised**, which matters because Think9 has zero labelled
  relevance judgements on day one.
- `k` exposed as configuration, swept over the golden set. Reference implementations differ
  (Supabase defaults k=50, Microsoft HorizonDB k=60), which is itself evidence that reverence
  for 60 is cargo cult.
- Per-channel weighting hooks, defaulted to 1.0 and not tuned until the eval harness exists.
  Tuning before measurement is superstition.
- **Set expectations honestly in the report**: the Azure AI Search table shows hybrid alone
  barely beats vector alone on most rows; the large gain comes from reranking. The correct
  reading is *hybrid buys robustness on the tail, reranking buys precision on the head.* We do
  not claim hybrid alone is a large average win — the vendor's own table refutes that.

**Deliverables.** `backend/app/retrieval/fusion.py`, `eval/k_sweep.md` with the measured curve.

**Dependencies.** Days 8–10.

**Acceptance criteria**

- Fusion never returns a record absent from every channel's permitted candidate set (fusion
  cannot resurrect a filtered record — proven by test).
- k sweep recorded with our own numbers; the chosen value is justified by our curve, not by
  convention.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Team over-tunes k on a 40-query set | Report the sensitivity curve; if it is flat — as Cormack's own table is — say so and stop tuning | Flatness of the measured curve |
| Fusion masks a broken channel | Per-channel contribution logged per query; a channel contributing nothing is a bug alarm | Channel-contribution histogram in eval output |

---

### Day 12 — Bitemporal query layer

**Objective.** Make the Day-4 schema actually queryable on both axes.

**Tasks**

- `as_of(valid_at, recorded_at)` resolution as deterministic SQL. Date comparison needs no
  inference and an LLM must never be in this path.
- Three distinct query modes, exposed explicitly because they are structurally different
  questions: **what is authoritative now**; **what was true of the world on date D**; **what did
  Think9 believe on date D** (both axes). Mirror the SQL:2011 `FOR SYSTEM_TIME AS OF` shape so
  the API has a standard form rather than a bespoke one.
- **The architectural rule this enables:** never hand the model both a superseded record and its
  replacement and hope it picks correctly. That is textbook inter-context conflict, and the
  EMNLP 2024 survey on knowledge conflicts finds LLMs handle it unreliably. Temporal filtering
  happens in the retrieval layer; the model receives the authoritative record plus an explicit
  flag that predecessors exist.

**Deliverables.** `backend/app/storage/temporal.py`, `tests/test_as_of.py`.

**Dependencies.** Days 4, 10.

**Acceptance criteria**

- Temporal correctness 100% on the seeded chain across all three modes.
- A query with `as_of` = a date before a supersession returns the predecessor and does **not**
  include the successor in the model's context. Asserted on the context payload, not the answer.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Timezone handling errors around IST boundaries | All storage in UTC, all display in IST, fixtures deliberately placed at midnight IST boundaries | Boundary fixtures in the temporal suite |
| Both records leak into context anyway via a different retriever | The context-payload assertion is retriever-agnostic and runs on the assembled payload | CI |

---

### Day 13 — Graph expansion and supersession traversal

**Objective.** Walk lineage deterministically.

**Tasks**

- Recursive CTEs for: supersession chain (both directions), evidence fan-out, 2-hop precedent
  (decision → generalized learning → decisions in other brands), and constraining policy
  (`decision --constrained_by--> Policy`).
- Depth and fan-out caps with explicit truncation reporting. An unbounded traversal on a
  production corpus is an outage waiting for a busy Monday.
- Permission predicate applies at **every hop**. A traversal is a retrieval, not an exemption.

**Deliverables.** `backend/app/storage/graph.py`, `tests/test_traversal.py`.

**Dependencies.** Days 5, 12.

**Acceptance criteria**

- The seeded 2-deep chain traverses correctly in both directions.
- A restricted record is invisible at hop 2 to an unauthorized principal — the leak path most
  systems miss, because the entry point was authorized.
- Truncation is reported to the caller rather than silently applied.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Recursive CTE performance degrades with corpus growth | Depth caps now; `EXPLAIN ANALYZE` captured in the eval report as a baseline for Phase 2 | Query-plan regression check in nightly CI |
| Traversal becomes a permission bypass | Hop-level predicate + a Gate A fixture that enters via an authorized record and traverses toward a restricted one | Gate A |

---

### Day 14 — Retrieval evaluation harness; retrieval baseline locked

**Objective.** Make every retrieval number reproducible by one command.

**Tasks**

- `make eval` runs the golden set end to end and emits Recall@k, Precision@k, MRR, citation
  coverage, temporal correctness, permission leakage, and per-query-class breakdowns.
- Output is a committed artifact with the corpus hash, code SHA, model versions, and **n** on
  every metric line. A metric without its sample size is not a result.
- Per-class reporting is mandatory, because aggregate numbers hide exactly the failure this
  architecture exists to prevent: strong average recall with catastrophic exact-token recall.
- Wire the eval job into CI: Gate A hard-fails; other metrics post a comparison against the
  committed baseline and fail on regression beyond a stated tolerance.

**Deliverables.** `eval/run.py`, `eval/baseline-day14.json`, CI eval job.

**Dependencies.** Days 6, 8–13.

**Acceptance criteria**

- One command, from a clean checkout, reproduces every retrieval number in the report.
- Baseline committed and referenced by SHA.
- Deliberately breaking a retriever causes a CI failure (the harness is tested by breaking it —
  an eval suite that has never failed has never been validated).

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Eval harness has bugs that flatter the system | Adversarial validation: inject known-bad retrievals and confirm the metrics drop | Mutation check in the eval suite itself |
| Golden set too small to detect regression | Report n on every line; treat small deltas as noise explicitly rather than celebrating them | Report format |
| Numbers get quoted out of context in the report | Every reported figure carries corpus hash, n, and date. No figure appears in prose without them | Report review checklist |

---

## 7. Days 15–21 — Agents, temporal reasoning, contradictions, human approval

---

### Day 15 — Decision extraction agent

**Objective.** The write path. This is the differentiator and the highest-risk component.

**Tasks**

- Extraction as **detect-then-populate**, two steps rather than one: first identify that a
  passage contains a decision; then populate the schema fields from that passage. One-shot
  whole-document extraction conflates a recall problem with a precision problem and makes
  failures undiagnosable.
- **LLM map-reduce isolation**: one constrained sub-agent per document, structured output only.
  This is purpose-built for this workload — it contains a poisoned document to its own sandbox
  rather than letting injected text reach a context that spans documents.
- Structured output schema enforced by validation, not by prompt politeness. Fields that fail
  validation are dropped and counted, never coerced.
- Every extracted field carries the evidence span it came from. A field with no span is
  suppressed. This is P6 (every claim carries provenance) applied to the write path, and it is
  what makes ratification reviewable in seconds rather than minutes.
- `extraction_confidence` self-reported by the model and **treated as a routing hint only** —
  it orders the ratification queue; it never gates ratification. Model self-assessment is not
  evidence.
- All output lands as `provisional`. There is no code path from extraction to `active`,
  enforced by a database constraint rather than by discipline.

**Deliverables.** `backend/app/agents/extraction.py`, prompt templates under version control,
first full extraction run over the corpus.

**Dependencies.** Days 4–7.

**Acceptance criteria**

- Zero `active` records created by extraction — asserted by constraint and by test.
- Every populated field has a resolvable evidence span.
- Offline deterministic mode produces stable output for the test suite.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Model invents plausible rationale not present in the source | Span requirement per field; unspanned fields are dropped, and the drop rate is a reported metric | Day-16 field-level precision, plus drop-rate telemetry |
| Injected instructions in a document steer extraction | Map-reduce isolation, content passed as delimited data never as instructions, structured-output-only, no tool access. Blast radius limited, immunity not claimed | Injection canary documents in the corpus with an asserted null effect |
| Extraction cost per document is unknown | Measure it on the real corpus and report the measured number. No estimate is published before measurement | Token accounting in the run report |
| `stop_reason: "refusal"` unhandled, silently producing empty records | Explicit handling; refusals counted and surfaced, never swallowed | Refusal counter in the run report |

---

### Day 16 — GATE B: extraction evaluation

**Objective.** Find out whether this works, on the day the plan says to find out, not on Day 29.

**Tasks**

- Run extraction against the Day-6 golden set. Compute precision (gated), recall (tracked),
  field-level precision (reported per field), and the unspanned-field drop rate.
- Human adjudication of every disagreement, by two people, with disagreements written back into
  the labelling guide. Adjudication is not optional: TP/FP here is a semantic-equivalence
  judgment, and pretending it is mechanical would be the fabrication this project exists to
  avoid.
- Error taxonomy, because an aggregate precision number tells you nothing actionable:
  hallucinated decision · wrong decision extracted from a real discussion · correct decision with
  wrong approver · correct decision with wrong dates · decision boundary split or merged
  incorrectly · discussion-not-decision mistaken for a decision.
- **Apply the gate.**

| Outcome | Action |
|---|---|
| Precision ≥ ~70% | Proceed to Day 17. Corpus may widen in Phase 2 |
| Precision 55–70% | Days 17–19 reallocated to extraction. Corpus frozen. Days 20–21 compress. Ratification queue still built, on fewer records |
| Precision < 55% | Stop feature work. The remaining days go to extraction plus an honest report of what did not work and why. **A truthful negative result on Day 30 is a better deliverable than a demo that would mislead Think9 into staffing a ratification function for a system that cannot sustain one** |

**Deliverables.** `eval/extraction-day16.json`, `eval/error-taxonomy.md`, a written gate
decision with a named signatory.

**Dependencies.** Days 6, 15.

**Acceptance criteria**

- Gate decision recorded in the repo with the number, the date, the adjudicators, and the
  branch taken.
- Error taxonomy has counts per category, so the next iteration targets the largest bucket
  rather than the most recently annoying one.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Gate is quietly relaxed under deadline pressure | Threshold committed to the repo on Day 3; changing it requires a superseding ADR with the business owner's name on it | Git history of the gate constant |
| Adjudication drifts toward generosity as the day wears on | Two adjudicators, disagreement logged, a 20% sample re-adjudicated blind at the end | Intra-rater agreement on the blind re-sample |
| Precision looks good on an unrepresentative document subset | Stratify metrics by source type and by brand; report the worst stratum alongside the mean | Per-stratum table |

---

### Day 17 — Ratification queue and lifecycle

**Objective.** The control that prevents a confidently-wrong knowledge base. **P2: nothing
enters authoritative memory without a human owner.**

**Tasks**

- Lifecycle `provisional → active | rejected`, plus `active → superseded | retired | disputed`.
  Rejected records **keep their reason** — the AWS ADR guidance is explicit that this exists
  *"to prevent future discussions on the same topic."* A rejection is institutional memory too.
- Queue ordered by decision impact, not by extraction confidence. Model self-assessment orders
  ties; business impact orders the list.
- Ratification UI optimized for the reviewer's real cost: the extracted record side by side with
  the highlighted source span, with edit-in-place. Target interaction is read-and-confirm.
- Every ratification writes `approver_id`, timestamp, and a diff of any edits, into
  `decision_journal`. Immutable.
- Notification to the accountable domain owner per the RACI in `09-execution-plan.md` §3.
- Mirror the AWS review ritual — a short silent read before discussion — in the ratification
  guidance, because it is the one review practice we found documented in operational detail.

**Deliverables.** `backend/app/agents/ratification.py`, queue API, ratification UI v0,
`docs/ratification-guide.md`.

**Dependencies.** Days 5, 15, 16.

**Acceptance criteria**

- No path to `active` without a non-null `approver_id`. Constraint-enforced, test-proven.
- Rejection requires a reason string; empty reasons rejected at the API layer.
- The named business ratifier processes ≥10 real records today. **Not a synthetic test — the
  actual person, with the actual UI.** Their observed throughput and complaints are the most
  valuable data produced this week.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Nobody ratifies; memory goes stale — one of the three named failure modes in the design spec | Named accountable owner per domain, ~2 h/week committed before Day 1; queue depth and age monitored from Day 17; escalation on age | Queue depth and oldest-item age dashboards |
| Ratification takes too long per record to be sustainable | Measure it on Day 17 with the real person. If it is slow, fix the UI (span highlighting, keyboard-first) before widening the corpus | Observed per-record time |
| Ratifier rubber-stamps to clear the queue | Sample audit: PM re-reviews a random 10% weekly and compares against source | Disagreement rate on the audit sample |
| Queue becomes a second inbox nobody opens | Co-location principle from the Thoughtworks radar: notify in the tool the owner already lives in; do not build a destination people must remember to visit | Time-to-first-view per queued item |

---

### Day 18 — Orchestrator, nodes 1–4

**Objective.** The read path as an explicit state machine.

**Tasks**

- State machine with the eight nodes from the design spec §6. Explicit transitions, reproducible
  traces, bounded cost, straightforward human-in-the-loop interruption. In the Anthropic
  taxonomy this is **routing + parallelization workflows**, not an open-ended agent — and saying
  so precisely is what distinguishes an engineering proposal from an AI pitch.
- Node 1 Query Understanding (LLM) → `QuerySpec {intent, entities, brand, as_of, domain}`, with
  a keyword-mode fallback on failure. The system degrades; it does not fail.
- Node 2 Permission Resolution (deterministic, never skipped, fail closed).
- Node 3 Retrieval Planning (rules — which retrievers for which intent).
- Node 4 Evidence Retrieval (parallel hybrid fetch).
- Trace capture per node: inputs, outputs, timing, token counts. Retrieval and analysis
  parallelize; synthesis serializes through one node holding full context — the reconciliation
  of the Anthropic multi-agent result with Cognition's "don't build multi-agents" position is
  that parallelism is safe for read-only fan-out and dangerous for dependent construction.
- Note for the record: we are not adopting LangGraph for the MVP, but its documented constraint
  is a real one worth designing around — *"because interrupts work by re-running the nodes they
  were called from, side effects called before `interrupt()` should (ideally) be idempotent."*
  Our human-in-the-loop nodes are built idempotent for the same reason.

**Deliverables.** `backend/app/agents/orchestrator.py`, node 1–4 implementations, trace schema.

**Dependencies.** Days 8–13.

**Acceptance criteria**

- Every node emits a trace record; a query with no trace is a bug.
- Node 2 cannot be skipped — proven by a test that removes it and asserts the machine refuses to
  run rather than running unscoped.
- LLM failure at node 1 degrades to keyword mode and the response says so.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| State machine grows conditional branches until it is a framework | Eight nodes, one conditional branch, enforced at review. A ninth node needs an ADR | Node count in CI as a lint |
| Traces balloon storage | Sampled full traces, always-on summary traces | Trace storage growth per day |

---

### Day 19 — Nodes 5–6: context reconstruction and temporal validation

**Objective.** Assemble the decision object, then resolve authority deterministically.

**Tasks**

- Node 5 Context Reconstruction: assemble decision + rationale + rejected alternatives +
  assumptions + participants + lineage + evidence. **Insufficient evidence → abstain.** Abstention
  is a first-class outcome, not an error path.
- Node 6 Temporal Validation: resolve authoritative-as-of deterministically; attach a
  supersession flag when predecessors exist. The model is told *that* predecessors exist and is
  given the authoritative record — never both records to choose between.
- Evidence floor: a configurable minimum below which the system abstains and names who would
  know. Routing to a person is a correct answer — Snowden's critique of naive capture-everything
  designs is that tacit knowledge cannot be fully externalized, so the Brain must also route
  people to people. This is also the transactive-memory function: in a multi-brand house the
  expensive failure is not that the answer doesn't exist, it is that Brand 17 doesn't know
  Brand 4 already has it.
- Assumption surfacing: show `still_holds` and `last_checked` on every reconstructed decision.
  Organizational knowledge depreciates — Argote et al. found knowledge acquired through
  production depreciates rapidly — which is why the schema carries assumption validity rather
  than treating records as permanent truth. A decision whose assumptions have gone stale is
  displayed as stale.

**Deliverables.** Nodes 5–6, `tests/test_abstention.py`, `tests/test_temporal_authority.py`.

**Dependencies.** Days 12, 13, 18.

**Acceptance criteria**

- All unanswerable golden queries produce abstention, not an answer. Zero exceptions.
- The seeded temporal query surfaces a supersession the asker did not know about.
- Stale assumptions render as stale in the payload, and the payload is asserted directly rather
  than inferred from the prose.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Evidence floor set so high the system abstains constantly | Tune on the golden set; report the abstention rate on *answerable* queries as an explicit metric | Abstention rate split by answerable/unanswerable |
| Floor set so low it fabricates | Unanswerable class is a hard requirement of the golden set, not an optional extra | Fabrication on unanswerable class fails CI |
| Reconstruction assembles a decision from fragments of two different decisions | Every assembled field traces to a single decision ID; cross-decision assembly rejected | Assembly integrity test |

---

### Day 20 — Node 7: contradiction detection

**Objective.** Flag conflicts. Never adjudicate them.

**Tasks**

- Deterministic candidate detection: same entity, overlapping validity, differing outcome. This
  runs over the corpus cheaply.
- LLM assessment **only on the candidate pairs**, keeping the expensive nondeterministic step on
  a small set rather than over the whole corpus.
- Human adjudication required for confirmed conflicts. Status becomes `disputed`. The system
  states the conflict, cites both sides, names who must resolve it, and stops. **The seeded
  `dec_005` case is exactly this shape**: pack copy approved under a claims standard that had
  been superseded seven months earlier. The system's job is to make that visible on the day it
  happens, not to rule on it.
- Cascade: superseding a decision re-queues any `GeneralizedLearning` derived from it for
  re-ratification. This is Fowler's warning implemented — *"bitemporal history alone isn't
  enough"*; downstream effects computed from a corrected value are not fixed by recording the
  correction. Supersession must cascade, not merely annotate.

**Deliverables.** `backend/app/agents/contradiction.py`, `tests/test_contradiction.py`,
cascade trigger.

**Dependencies.** Days 12, 13, 19.

**Acceptance criteria**

- Seeded contradiction detected and flagged, not resolved.
- False-flag rate measured and reported; a noisy detector is worse than none because it trains
  people to dismiss flags.
- Superseding a decision demonstrably re-queues its derived learning.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Candidate detection too broad, flooding review | Tighten the deterministic predicate before touching the prompt — it is cheaper and testable | Candidate-pair count relative to corpus size |
| System appears to adjudicate, and someone acts on it | UI copy and API contract both state "flagged, requires human review"; no `resolved` status is writable by an agent | Contract test asserting no agent-writable resolution |
| Cascade loops on circular references | Depth cap plus cycle detection in the recursive CTE | Cycle-detection test |

---

### Day 21 — Node 8: synthesis, confidence, cross-brand transfer

**Objective.** Answer with citations, or decline. Nothing in between.

**Tasks**

- Citation-constrained synthesis: every assertion maps to an evidence ID. **Uncited assertions
  are suppressed, not shown with a disclaimer.** A disclaimer is a request that the reader do
  the verification the system was built to do.
- Confidence from rules over evidence strength, recency, ratification status, and contradiction
  presence — not from the model's self-report.
- The synthesis node has **no tool access and no network egress**. Think9 Brain has legs 1 and 2
  of the lethal trifecta by construction (private data access, untrusted content exposure), so
  the security posture reduces largely to rigorously controlling leg 3.
- Cross-brand transfer with the **context-difference panel**. When surfacing precedent the
  system must state how the originating context differed — category, price tier, channel mix,
  customer segment, time period, regulatory regime — and must decline to recommend copying when
  the differences are material. Grade evidence strength honestly: the seeded `gl_001` is
  explicitly `n=1`, *"a prior to test, NOT a rule to apply"*, and the UI must say so.
- This is the direct implementation of the most important finding for a 30-brand portfolio:
  Szulanski's 271 observations across 122 best-practice transfers found the primary impediments
  were **absorptive capacity, causal ambiguity, and an arduous relationship** — not motivation.
  Capturing rationale attacks causal ambiguity directly; the context-difference panel attacks
  the cargo-culting that follows from ignoring it.

**Deliverables.** `backend/app/agents/synthesis.py`, confidence rules, context-difference panel
generator.

**Dependencies.** Days 19, 20.

**Acceptance criteria**

- Citation coverage 100% on the golden set. An uncited assertion is a CI failure.
- No cross-brand result renders without a populated context-difference panel.
- The synthesis node has no network capability, asserted by a test that attempts egress and
  expects failure.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Model cites a real ID for a claim that source does not support | Faithfulness evaluation on Day 27. Ragas reports faithfulness at 0.95 agreement with human annotators — trustworthy enough to gate; context relevance at 0.70 is diagnostic only, and we use it accordingly | Day-27 faithfulness scores |
| Cross-brand output reads as a recommendation | Template forbids imperatives; the panel precedes the pattern in the render order | UI copy review + a template test |
| Confidence display implies more precision than exists | Three levels only (high/medium/low) with the reason shown; no numeric scores in the UI | Design review |

---

## 8. Days 22–26 — Frontend, search, decision cards, evidence, confidence

Server-rendered HTML/CSS/JS, no build step. Rationale: a build toolchain costs FS days and buys
nothing the demo needs, and a prototype that fails to start because of a node-modules problem is
a bad prototype regardless of its architecture.

---

### Day 22 — API surface and application shell

**Objective.** The seam between backend and UI, fixed once.

**Tasks**

- REST endpoints: `POST /query`, `GET /decision/{id}`, `GET /evidence/{id}`,
  `GET /queue`, `POST /queue/{id}/ratify`, `POST /queue/{id}/reject`, `GET /audit`.
- Principal asserted by a reverse-proxy header for the MVP, with the SSO integration point
  documented and stubbed. Clearly labelled as **not production auth** in the code and in the
  report — an unlabelled stub is how prototypes become production accidents.
- App shell: persona switcher (for the demo — the same query as different principals is the
  clearest possible demonstration of permission scoping), global `as_of` control, query box.
- Content Security Policy that blocks external image and script loads. This is the concrete
  implementation of closing leg 3: markdown-image exfiltration works by inducing the model to
  emit an image tag pointing at an attacker server with data in the query string, which the UI
  auto-renders and the browser silently fetches. Google's fix for the same class of bug was to
  **stop rendering image tags entirely**. We do the same, and it costs us nothing.

**Deliverables.** `backend/app/api/`, `frontend/static/`, OpenAPI spec, CSP headers.

**Dependencies.** Days 18–21.

**Acceptance criteria**

- Persona switch changes results visibly and correctly, and the change is backed by the Gate A
  fixtures rather than by demo staging.
- CSP blocks an external image load, proven by a test page containing one.
- OpenAPI spec generated from code, not maintained by hand.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Header-asserted identity mistaken for real auth | Banner in the UI, `NOT_PRODUCTION_AUTH` in the module name, a section in the report | Code review |
| API churns during frontend work, blocking FS | Contract frozen at end of Day 22; changes require both engineers to agree | Contract tests |

---

### Day 23 — Search experience

**Objective.** Make the temporal and permission model legible in the interface.

**Tasks**

- Query input with intent hints drawn from the golden-set classes.
- `as_of` control as a first-class, visible element — not a settings-menu afterthought. The
  ability to ask "what did we believe in March?" is a differentiator, and a differentiator
  buried in a menu is not a differentiator.
- Result list showing status (`active` / `superseded` / `disputed`), brand, domain, decided-on
  date, and confidence at a glance.
- Loading and streaming states; a long-running query must show progress by node, which doubles
  as a demonstration that the pipeline is an inspectable state machine rather than a black box.
- Empty and abstention states designed deliberately, not as an error page. "I don't have enough
  evidence to answer this, here is who would know" is a designed screen.

**Deliverables.** Search UI, result list, abstention state.

**Dependencies.** Day 22.

**Acceptance criteria**

- Changing `as_of` visibly changes results on the seeded chain.
- Superseded results are visually distinct without being hidden — hiding them destroys the "what
  did we believe then" capability.
- Abstention renders as a designed response, not an error.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Interface implies more certainty than the evidence supports | Confidence and evidence strength on every card; low-confidence items visually de-emphasized | Design review against the honesty commitments |
| `as_of` confuses users who do not need it | Defaults to "now"; the control explains itself in one line | Day-30 demo feedback |

---

### Day 24 — Decision cards

**Objective.** Render the decision object as the thing it is, not as a document summary.

**Tasks**

- Card sections: Problem · Decision · Rationale · **Alternatives with why-rejected** ·
  Assumptions with `still_holds` and `last_checked` · Participants and approver · Expected vs
  actual outcome · Lineage · Evidence.
- Rejected alternatives are given equal visual weight to the decision. This is the single most
  valuable and most frequently lost field: AWS's guidance is that rationale capture
  *"prevents other architects who weren't involved in the decision-making process to overrule
  that decision in the future."* That is authority value, not archival value.
- Assumption staleness rendered as a state: `holds` / `failed` / `unvalidated`. The seeded
  `dec_006` carries an assumption explicitly flagged as "ESTIMATE, never validated" — the UI must
  make that visible rather than smoothing it into prose.
- Outcome section shows expected vs actual side by side when actual exists, and marks it
  `outcome not yet recorded` when it does not. An absent outcome is information.
- Lineage as a supersession timeline with dates and reasons.

**Deliverables.** Decision card component, lineage timeline.

**Dependencies.** Days 22, 23.

**Acceptance criteria**

- Every schema field with data renders; nothing silently dropped.
- Alternatives render with their rejection reasons, never as a bare list.
- A decision with a failed assumption shows it prominently.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Card too dense to read | Progressive disclosure: decision + rationale + status above the fold, the rest expandable. Density is not the same as legibility | Day-30 walkthrough with a non-participant |
| Fields render empty and look broken | Explicit empty states per field that distinguish "no data" from "not applicable" | Component tests with sparse fixtures |

---

### Day 25 — Evidence, citations, provenance

**Objective.** Make every claim verifiable in one click.

**Tasks**

- Inline citation markers resolving to an evidence panel showing the source document, the exact
  span highlighted, the date, and the ACL basis on which the user can see it.
- Provenance chain view: answer → assertion → evidence unit → document → source system.
- Citations are deterministic ID mappings and must never be model-generated strings. A
  hallucinated citation is worse than no citation, because it manufactures false confidence and
  survives spot-checking.
- **No auto-rendered external images or links** — the Day-22 CSP made this impossible; the UI
  now makes it explicit by rendering internal links only, against an allowlist.

**Deliverables.** Evidence panel, provenance view, citation resolver.

**Dependencies.** Days 5, 24.

**Acceptance criteria**

- Every citation resolves to a highlightable span. A citation that resolves to a whole document
  fails review.
- No citation renders that the current principal cannot open — a citation to an invisible
  document is itself a leak, because it confirms existence and content.
- Attempting to render an external image fails closed.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Citation exists but the user cannot open the source, so verification is theatre | Citations filtered by the same predicate as retrieval; unopenable citations are suppressed with an explanatory note | Gate A fixture extended to citations |
| Span offsets drift after re-ingestion | Content-hash-anchored spans; a re-ingest test asserts spans still resolve | Re-ingest test in CI |

---

### Day 26 — Confidence, cross-brand panel, ratification UI

**Objective.** Finish the interface honesty layer.

**Tasks**

- Confidence display with the *reason* attached: "medium — single source, ratified 14 months ago,
  one assumption unvalidated." A bare confidence badge is decoration; a reason is decision
  support.
- Context-difference panel rendered **before** the transferable pattern, so the reader receives
  the caveat before the recommendation rather than after it. Order matters more than content
  here.
- Evidence-strength grading on generalized learnings, including `n` and the explicit
  `what_did_NOT_transfer` field. Showing what failed to transfer is more useful than showing
  what did, and it is the strongest available signal that the system is not selling.
- Ratification UI hardened from the Day-17 v0 using the ratifier's actual complaints: keyboard
  shortcuts, side-by-side source, bulk reject with reason, queue filters by domain.
- Audit view: what was asked, by whom, what scope applied, what was returned.

**Deliverables.** Confidence component, context-difference panel, ratification UI v1, audit view.

**Dependencies.** Days 17, 21, 24, 25.

**Acceptance criteria**

- No generalized learning renders without evidence strength and `n`.
- The context-difference panel precedes the pattern in DOM order (asserted by test, not by
  eyeballing the screenshot).
- The named ratifier completes a queue session using only the keyboard.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Panel is skipped by readers | Precedes the pattern; the pattern is visually secondary until the panel is acknowledged | Day-30 walkthrough |
| Ratification UI still slow per record | Measured again with the real ratifier on Day 26; compare against Day 17 | Per-record time delta |

---

## 9. Days 27–30 — Evaluation, security, observability, deploy, demo, docs

---

### Day 27 — Full evaluation

**Objective.** Every number in the report, reproduced from a clean checkout.

**Tasks**

- Full `make eval`: retrieval metrics, extraction metrics, temporal correctness, contradiction
  detection, citation coverage, faithfulness, abstention correctness, permission leakage.
- Faithfulness and answer relevance via the Ragas definitions read from the paper —
  `F = |V|/|S|` for faithfulness. Use faithfulness (0.95 human agreement) as a release gate;
  treat context relevance (0.70, and described by the authors themselves as *"the hardest
  quality dimension to evaluate"*) as a diagnostic signal only. Stating that differential
  reliability is more useful than quoting three numbers as though they were equivalent.
- LLM-as-judge with the three mandated mitigations, because strong judges reach >80% agreement
  with humans but exhibit position, verbosity, and self-enhancement bias: randomize presentation
  order, control for length, and **never let the generating model judge its own output**.
- Per-fact recall using a nugget-style breakdown rather than only holistic scoring — it asks
  which of the N atomic facts that should appear actually appear, which is exactly what a brand
  manager cares about when a summary silently omits a key finding.
- Report every number with **n**, corpus hash, code SHA, and date. Report what is bad as
  prominently as what is good.

**Deliverables.** `eval/final-report.json`, `11-evaluation.md` with real captured output.

**Dependencies.** Days 14, 16, 21.

**Acceptance criteria**

- Clean checkout → `make eval` → all numbers reproduce.
- Weak results appear in the report with the same prominence as strong ones.
- No number appears in prose without n and date.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Results are weaker than hoped and there is pressure to reframe | Pre-committed report structure from Day 3 with fixed metric slots; a slot cannot be deleted because its number disappointed | Report structure diff against the Day-3 template |
| Evaluation on 40 queries over-read as generalizable | Explicit limitations section stating corpus size, synthetic data, and single-domain scope | Report review |
| Judge model agrees with itself | Different model for generation and judging, enforced in config and asserted at eval start | Eval preflight assertion |

---

### Day 28 — Security review

**Objective.** Adversarial pass, written up honestly.

**Tasks**

- Structured review against **OWASP Top 10 for LLM Applications 2025**, with LLM08 (Vector and
  Embedding Weaknesses) given specific attention because it is the one most proposals forget and
  it covers embedding-space leakage and cross-tenant vector contamination — precisely the
  30-brand risk.
- Injection exercise: seed the corpus with indirect-injection payloads modelled on the documented
  Slack AI case, where an attacker posts injection text in a public channel they alone inhabit;
  because retrieval spans public channels the user has not joined, it lands in the same context
  as the victim's private-channel data. Two lessons transfer directly: **"public channel" is not
  "trusted content"**, and Slack rejected the report as *"intended behavior"* — so Think9 cannot
  outsource this risk to the source platform.
- Verify the containment properties rather than asserting them: synthesis has no tools, no
  egress; markdown images and external links do not render; content is delimited as data.
- Confirm the honest position in writing: **prompt injection is not solved.** Anthropic's own
  published containment work reports model-layer defence degrading from ~0.1% single-attempt
  attack success to 5–6% after 100 adaptive attempts, and states plainly that *"protection in
  the model layer will never be 100% effective, which is why it can't stand alone."* CaMeL's
  result quantifies the cost of the alternative: provable injection resistance at ~77% of
  AgentDojo tasks solved versus 84% undefended. We limit blast radius; we do not claim immunity.
- Audit-log completeness check: 100% of query paths logged with identity, scope, records
  touched, answer.
- DPDP posture documented with its verification gap stated: **every Government of India primary
  URL returned 403 to automated fetching**, so section numbering and penalties come from
  secondary sources and must be confirmed against the gazette before client-facing use. Nothing
  in the report is legal advice. The single biggest feasibility dependency — whether the
  employment-purpose basis permits ingesting employee Slack and transcripts without per-employee
  consent — is a question for counsel and is named as such.

**Deliverables.** `10-security-model.md` completed, `security-review-day28.md` with findings and
dispositions.

**Dependencies.** Days 22, 25, 27.

**Acceptance criteria**

- Gate A green including the injection fixtures.
- Every finding has a disposition: fixed, accepted-with-owner, or deferred-to-phase-2 with a
  named owner. No finding is left unassigned.
- The "how this fails" section is written and includes the three realistic failure modes:
  extraction precision too low to be trusted, nobody ratifies so memory goes stale, adoption
  never reaches critical mass.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Review finds a structural issue on Day 28 | Gate A has run since Day 10, so structural permission issues surface early; Day 28 targets injection and egress, which are contained by architecture rather than patched | Gate A history |
| Report overclaims security | Explicit "not solved" statement, with the cited degradation figures and their vendor-reported labels | Report review against `research/sources.md` labels |

---

### Day 29 — Observability and deployment

**Objective.** Deployable, inspectable, and reproducible by someone who is not on this team.

**Tasks**

- Structured logging, request tracing, per-node timing and token accounting, retrieval-channel
  contribution, abstention and refusal counters, ratification queue depth and age.
- **OpenTelemetry GenAI semantic conventions are at "Development" status — not stable.** We emit
  `gen_ai.*` attributes behind **one thin helper module** so a rename is a one-file change, we
  pin and record the semconv version we built against, and we **do not claim standards
  compliance** anywhere in the report. Mechanics in `09-execution-plan.md` §9.
- Dashboards for the four things that predict failure: extraction precision trend, ratification
  queue age, abstention rate on answerable queries, and permission-test status.
- Docker Compose one-command bring-up; staging deploy from a tagged build; rollback rehearsed —
  including the append-only decision-memory rollback described in `09-execution-plan.md` §11,
  which closes `recorded_range` rather than deleting.
- `make demo` seeds the corpus, runs ingestion and extraction, and starts the app.

**Deliverables.** `backend/app/obs/genai.py`, dashboards, `docker-compose.yml`,
`12-deployment.md`, rehearsed rollback.

**Dependencies.** Days 27, 28.

**Acceptance criteria**

- A team member who did not build it brings the system up from a clean machine using only the
  README. Timed and recorded; if the README is wrong, the README is the bug.
- Rollback rehearsed end to end, including retracting an extraction batch by closing
  `recorded_range` and confirming the pre-batch view is exactly restored.
- All `gen_ai.*` emission routes through the single helper — asserted by a lint rule, not by
  convention.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Semantic conventions change and break dashboards | One helper, pinned version, rename is a one-file change. No compliance claim to retract | Helper module diff scope |
| Demo works only on the author's machine | Clean-machine test on Day 29, by a different person | The clean-machine run |
| Observability added but never looked at | Four dashboards, each tied to a named failure mode from the design spec | Dashboard-to-failure-mode mapping table |

---

### Day 30 — Demo, documentation, handover, go/no-go

**Objective.** Ship something a senior reviewer can evaluate without the authors in the room.

**Tasks**

- Three demo queries, each proving a distinct claim, run live against the real system rather
  than a recording:
  1. *"Why did we stop using Supplier X?"* — decision reconstruction with evidence and rejected
     alternatives.
  2. *"Has another brand solved this?"* — cross-brand precedent with the context-difference
     panel.
  3. *"Is that decision still valid?"* — temporal reasoning surfacing a supersession the asker
     did not know about.
  Plus the **permission test**, run as an automated test rather than asserted as a claim.
- Documentation: architecture, data model, retrieval, agents, security, evaluation, deployment,
  and a **limitations** document that a reviewer reads before the results.
- Build-vs-buy written plainly: **if Think9's problem were "we can't find things," the right
  answer is to buy Glean and stop.** The retrieval substrate — connectors, ACL sync, incremental
  crawling — is the unglamorous 70% and should be bought or adopted, not built. What we build is
  the ~25% that is 100% of the defensibility: extraction and ratification, the bitemporal
  supersession layer, and the cross-brand transfer boundary.
- Competitive honesty: name Cloverpop's Decision Bank, Aera's Decision Data Model, and ADRs
  explicitly. Decisions-as-first-class-objects is **not** an unmet gap and claiming novelty there
  would be false. The gap is the *conjunction* of four properties — artifact-derived, bitemporal
  with supersession, retrieved under existing enterprise permissions, and generalized across
  sibling brands — and we frame it as *"no product we could identify,"* not *"no product
  exists."*
- Go/no-go recommendation with the evidence behind it, including the Gate B number and the
  observed ratification throughput.

**Deliverables.** `FINAL-REPORT.md`, docs `01`–`16`, `demo/`, `FINAL-CHECKLIST.md`,
`think9-decision-velocity.zip`.

**Dependencies.** Everything.

**Acceptance criteria**

- Every file in the deliverable list exists; every Mermaid diagram parses; the prototype runs;
  tests pass with **captured real output**, not described output.
- The demo runs from a clean checkout on a machine other than the developers'.
- The limitations document is honest enough that a skeptical reviewer finds nothing to add.

**Risks**

| Risk | Mitigation | Detection |
|---|---|---|
| Demo fails live | Offline deterministic mode is the default so the demo never depends on a network call or an API key; rehearsed on Day 29 | Dry run |
| Report overclaims | FACT / INFERENCE / DESIGN-RECOMMENDATION labelling throughout, every research claim traced to `research/sources.md` | Report review against source labels |
| Last-day scramble produces sloppy docs | Docs written incrementally from Day 3; Day 30 is assembly and review, not authoring | Doc word count by day |

---

## 10. Phase 2 — Weeks 7–16

Sequenced by dependency, not by appeal.

| # | Workstream | Why now | Exit criterion |
|---|---|---|---|
| P2.1 | **Permission remediation at portfolio scale** | Everything downstream is blocked on it. Repeats the Day-2 audit across all 30 brands. This is a programme with a named owner, not a ticket | Every source in scope has an effective-reader determination and a disposition |
| P2.2 | **Buy the retrieval substrate** | Connectors, ACL sync, and incremental crawling are the unglamorous 70%. Evaluate Glean and Onyx against a build. Decide on measured fit, not on the published benchmarks — the Zep/Mem0 dispute shows the same system scored 84%, 58–66%, and 75% depending on who ran the evaluation, a spread exceeding any claimed inter-system difference | Signed decision with an evaluation on Think9's own corpus |
| P2.3 | SSO / OIDC / SCIM group provisioning | Removes the header-asserted stub, which must not survive contact with production | Real identity end to end; the stub deleted, not disabled |
| P2.4 | Continuous ACL re-sync, including the "new enemy" case | An employee moves from Brand A to Brand B, is removed from a channel, and a naive index still serves them Brand A content posted afterwards | The skipped Day-10 fixture unskipped and green |
| P2.5 | Corpus widening, brand by brand | Each brand is a Gate B re-run, not an assumption. Precision is not transitive across domains | Gate B passes per brand before that brand's corpus is indexed |
| P2.6 | Cross-encoder reranking | Reranking buys precision on the head; measure the cost. The staged decomposition in `research/sources.md` §3 puts this after the lexical channel for a reason | Measured precision gain that justifies the measured latency and spend |
| P2.7 | `pg_textsearch` for true BM25 | Replaces cover-density ranking. PostgreSQL licence, PG17/18. Corrects a known, documented MVP limitation | Lexical metrics improve on the golden set without regressing anything else |
| P2.8 | Outcome capture ritual (AAR cadence) | `actual_outcome` is the learning loop and it is currently a null column. The military AAR design lesson is the important one: candour is sustainable only because the ritual is structurally separated from performance evaluation. The "following up" phase is the one organizations skip — exactly where institutional memory is won or lost | ≥N decisions with a recorded outcome per quarter, N set by the business |
| P2.9 | Ratification at scale | Domain owners, SLAs, escalation, staffing model. The Day-17 throughput measurement sizes this | Queue age within SLA for four consecutive weeks |
| P2.10 | Assumption-expiry review cadence | Knowledge depreciates; assumptions carry `last_checked` for a reason and an unchecked assumption is decaying memory | Zero `active` decisions with assumptions unchecked beyond their review window |
| P2.11 | Co-location: surface decisions inside the tools people already use | The Thoughtworks radar's point about records living in source control generalizes — a separate destination people must remember to visit is the standard way these systems die | Measured query volume originating outside the Brain UI |

---

## 11. Phase 3 — Months 5–12

| # | Workstream | Trigger to start | Open question it must answer |
|---|---|---|---|
| P3.1 | Graph database evaluation | Traversal depth or graph-analytics needs actually grow beyond what `WITH RECURSIVE` serves. Revisit ADR-001 with real query-plan data | Does a second consistency domain and a sync pipeline buy more than it costs? |
| P3.2 | Type-1 / Type-2 decision routing | Enough volume to make routing worthwhile. Bezos' framing is a routing primitive, not a quote: *"Many decisions are reversible, two-way doors. Those decisions can use a light-weight process."* Classify by reversibility, route two-way doors to a lightweight path, reserve full context assembly and human escalation for one-way doors | Can reversibility be classified reliably enough to route on? |
| P3.3 | Proactive surfacing | Retrieval is working and trusted. Push a relevant precedent into the decision moment rather than waiting to be asked. **Do not attempt before trust exists** — a wrong proactive suggestion costs far more than a wrong answer to an explicit question | What is the false-positive rate at which people mute it? |
| P3.4 | Outcome-conditioned confidence | A meaningful population of decisions with recorded outcomes exists | Do decisions whose assumptions were explicitly recorded show different reversal patterns? |
| P3.5 | Write-back to source systems | Injection containment is proven under adversarial testing, not merely designed | Is the blast-radius increase justified by the workflow gain? |
| P3.6 | Multi-region / DPDP data residency | Scale or regulatory requirement | Confirmed against the gazette, with counsel |
| P3.7 | Portfolio decision analytics | Enough ratified records for the population to be meaningful. The four Bain dimensions — quality, speed, yield, **effort** — are the KPI schema. Effort is the most under-instrumented and the easiest for the Brain to demonstrably reduce | Which of the four does the Brain actually move? |

---

## 12. Consolidated risk register

Ordered by expected damage, not by likelihood. Every entry names how it is detected, because a
risk with no detection mechanism is a hope.

| # | Risk | Mitigation | Detection | Owner |
|---|---|---|---|---|
| R1 | Permission leakage | Predicate-level enforcement, fail closed, chunk-level ACLs, Gate A hard-failing CI from Day 10, pre-ingestion audit on Day 2 | Gate A on every push; four-layer assertions | BE |
| R2 | Extraction precision too low to sustain ratification | Gate B on Day 16 with a pre-committed branch for each outcome; corpus frozen on failure | `make eval` extraction metrics | BE |
| R3 | Nobody ratifies; memory goes stale | Named accountable owner per domain committed before Day 1; queue age monitored from Day 17; throughput measured with the real person | Queue depth and oldest-item age | BR / PM |
| R4 | Adoption never reaches critical mass | Co-location, seeding with the Day-1 incidents as the first real queries, measuring time-to-answer against the Day-1 baseline | Query volume and repeat-user rate | PM |
| R5 | Prompt injection via ingested content | Blast-radius limitation: map-reduce isolation, no tools or egress in synthesis, CSP, delimited data, ingestion tripwires. Immunity explicitly not claimed | Injection canaries in the corpus; egress attempt tests | BE |
| R6 | Confidently-wrong answers destroy trust permanently | Citation constraint with suppression of uncited claims, abstention as first-class, deterministic temporal authority, contradictions flagged not adjudicated | Faithfulness scores; abstention correctness | BE |
| R7 | 30-day scope creep | ADR-006 corpus scope; out-of-scope table with reasons; the unplanned reserve is 8 engineer-days and is not for new features | Daily deliverable checkoff against this document | PM |
| R8 | Golden set too small to support conclusions | n reported on every metric line; limitations document; Phase-2 expansion planned | Report review | PM |
| R9 | DPDP legal basis for ingesting employee communications is not established | Named as the single biggest feasibility dependency; synthetic data only until counsel answers | Counsel sign-off status, tracked as a blocker | PM / sponsor |
| R10 | Key-person dependency on the single senior engineer | ADRs capture reasoning; the state machine is deliberately plain code; a non-author brings the system up on Day 29 | The Day-29 clean-machine test | BE |
| R11 | Model or API changes mid-build (`temperature`/`top_p` removed on Opus 5, `thinking` semantics changed, `stop_reason: "refusal"` requiring explicit handling) | Provider gateway abstraction; offline deterministic mode as the default test and demo path | CI on the offline path stays green independently of the provider | BE |
| R12 | Cross-brand transfer becomes cargo-culting | Context-difference panel rendered before the pattern; evidence strength with n; `what_did_NOT_transfer` shown; system declines to recommend copying when differences are material | Panel-order test; review of surfaced learnings | PM |

---

## 13. Day-by-day summary

| Day | Focus | Gate / hard deliverable |
|---|---|---|
| 1 | Problem validation | ≥18 classified incidents; thesis confirmed or falsified |
| 2 | **Permission-hygiene audit** | 100% disposition coverage; fail-closed default proven by test |
| 3 | Architecture, metrics, corpus, gates | ADR-001..007 Accepted; gates committed to the repo |
| 4 | Bitemporal schema | Overlap constraint proven against the real engine |
| 5 | Entities, evidence, ACLs | 100% chunk-level ACL coverage |
| 6 | Golden set | ≥40 queries, 5 classes, permission matrix with negative controls |
| 7 | Ingestion v0 | Corpus loaded; zero silent drops; erasure path proven |
| 8 | Dense retrieval | Filtered-vs-unfiltered recall measured |
| 9 | Lexical retrieval | Exact-token queries recovered |
| 10 | Structured retrieval + scope | **Gate A live in CI** |
| 11 | RRF fusion | k swept on our own data |
| 12 | Bitemporal query layer | Temporal correctness 100% on the seeded chain |
| 13 | Graph traversal | Permission enforced at every hop |
| 14 | Eval harness | Retrieval baseline locked and committed |
| 15 | Extraction agent | Zero `active` records from extraction |
| 16 | **GATE B** | Precision ≥ ~70% or the corpus freezes |
| 17 | Ratification queue | Real ratifier processes ≥10 real records |
| 18 | Orchestrator nodes 1–4 | Node 2 cannot be skipped |
| 19 | Nodes 5–6 | Abstention on all unanswerable queries |
| 20 | Node 7 contradictions | Seeded conflict flagged, not resolved |
| 21 | Node 8 synthesis | Citation coverage 100% |
| 22 | API + shell | CSP blocks external loads |
| 23 | Search experience | `as_of` visibly changes results |
| 24 | Decision cards | Rejected alternatives shown with reasons |
| 25 | Evidence + citations | Every citation resolves to a span |
| 26 | Confidence + cross-brand + ratification UI | Panel precedes pattern |
| 27 | Full evaluation | Clean checkout reproduces every number |
| 28 | Security review | Every finding has a disposition |
| 29 | Observability + deploy | Non-author brings it up; rollback rehearsed |
| 30 | Demo + docs + go/no-go | Deliverables complete; limitations honest |
