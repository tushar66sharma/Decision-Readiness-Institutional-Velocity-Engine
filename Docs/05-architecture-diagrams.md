# 05 — Architecture Diagrams

Ten Mermaid diagrams in [`diagrams/`](diagrams/). Each one is making an **argument**, not just
depicting boxes. This document states what each is arguing and what to look at.

All render in any Mermaid-compatible viewer (GitHub, VS Code, mermaid.live). **Pre-rendered
PNGs are also committed to [`diagrams/rendered/`](diagrams/rendered/)** — a Mermaid fence is
invisible in a PDF export or a plain markdown preview, which for a submission document means
the diagram is effectively missing. The `.mmd` files remain the source of truth; the PNGs are
build artifacts, regenerated with:

```bash
npx @mermaid-js/mermaid-cli -i diagrams/<name>.mmd -o diagrams/rendered/<name>.png -b white -s 3
```

They are dark-theme-oriented; colour is used consistently across all ten:

| Colour | Meaning |
|---|---|
| 🟩 Green | Deterministic code |
| 🟪 Purple | LLM-powered |
| 🟧 Orange | Human gate — required, no exceptions |
| 🟥 Red | Danger, restricted, or a documented failure mode |
| 🟨 Yellow | Design rule or honest caveat |
| ⬜ Dashed grey | Deferred to a later phase |

---

## 1. `architecture.mmd` — the whole system

**Argument:** this is a modular monolith with real internal boundaries, not a microservice
diagram drawn for effect.

**Look at:** the box labelled *Think9 Brain — modular monolith (single deployable)*. Eight
numbered layers sit inside one deployment unit. Dashed components are explicitly Phase 2+, so
the MVP boundary is visible rather than implied.

**The detail that matters:** the orange **HUMAN RATIFICATION** node sits between decision
extraction and the knowledge store. There is no path from an agent to authoritative memory
that bypasses it. That single edge is what separates this from a system that confidently
accumulates its own errors.

---

## 2. `data-ingestion.mmd` — the write path

**Argument:** ACL propagation and human ratification are pipeline stages, not afterthoughts.

**Look at:** the `ACL resolved?` gate. If the connector cannot resolve permissions, the
document is **quarantined and not indexed** — fail closed, following Elastic's documented
default where an empty access-control field makes a document invisible rather than public.

**The detail that matters:** the step *"Project ACLs onto EVERY chunk."* Microsoft documents
this explicitly for Azure AI Search — if a skillset chunks documents, ACL fields must move to
index projections or chunk-level references go unfiltered. Embeddings inherit no permissions
on their own. **This is where most home-grown RAG systems leak,** and it is one box.

Also note the callout explaining why the MVP starts with only three sources: extraction
precision is the make-or-break variable, and it must be proven on a narrow high-signal corpus
before the funnel widens.

---

## 3. `agent-orchestration.mmd` — the query state machine

**Argument:** this is a workflow with predefined code paths, not an autonomous agent — and the
distinction is deliberate.

**Look at:** it is a `stateDiagram`, not a flowchart with loops. Eight nodes, one conditional
branch. Each node carries a note stating its **failure mode** and **when it must not act**.

**The details that matter:**
- **ABSTAIN** is drawn as a first-class terminal state reachable from three different nodes,
  not as an error path. *"I don't have enough evidence; here is who would know"* is a correct
  answer.
- Nodes 2 (Permission) and 6 (Temporal) are annotated **"NEVER skipped."** They are not
  optimizations.
- Node 7 shows the cost-control pattern explicitly: deterministic code finds candidate
  contradiction pairs; the LLM only *assesses* them; the node is skipped entirely when there
  are no candidates.

---

## 4. `retrieval-pipeline.mmd` — hybrid retrieval

**Argument:** plain vector search is insufficient, and the fix is architectural rather than a
better embedding model.

**Look at:** all three retrievers carry the permission and temporal predicates **inside**
their own SQL. Filtering happens in the query, not after it.

**The detail that matters:** the note at the bottom. We do not pass a superseded decision and
its replacement to the model and hope it picks correctly — the EMNLP 2024 knowledge-conflicts
survey shows LLMs handle inter-context contradiction unreliably. Authority is resolved
deterministically *before* the model sees anything.

Also visible: `k` in the RRF box is annotated as tunable. Cormack's paper says k=60 *"was
fixed during a pilot investigation"*, with the actual optimum at k=80 in their own table.
Treating it as a constant is a cargo cult.

---

## 5. `decision-memory.mmd` — the data model

**Argument:** a decision is a typed object with fields that no document contains.

**Look at:** the `ALTERNATIVE` entity, and specifically `why_rejected` — annotated in the
diagram as *"the highest-value field in the schema."* It is the one thing no amount of search
can recover, and per Szulanski it is exactly the causal ambiguity that blocks transfer between
brands.

**The details that matter:**
- `ASSUMPTION.still_holds` is nullable, because `null` means *never validated* — a distinct
  and important state from true or false. The seeded data uses it for the Rs 1.4L threshold
  that was flagged in March 2025 and never checked.
- Two separate self-relations on `DECISION`: `prov_wasRevisionOf` (supersedes) and `amends`.
  A single boolean flag would be insufficient — a distinction the ADR community learned the
  hard way.
- `EVIDENCE_UNIT.acl_groups` is annotated *"PROJECTED from parent document"* — the schema-level
  expression of the chunking hazard above.

---

## 6. `temporal-memory.mmd` — bitemporal reasoning

**This is the diagram to show if you only show one.**

**Argument:** *"what was true then"* and *"what is authoritative now"* are structurally
different queries, and both must be answerable.

**Look at:** the three-question panel. The same question — *who is our extract supplier?* —
has three different correct answers depending on the two time parameters. That table is the
entire differentiator in one view.

**The details that matter:**
- The axes are labelled with Fowler's naming (*actual time* / *record time*) because
  "valid/transaction time" was found to confuse non-engineers — and this diagram is shown to
  executives.
- The valid-time box notes PG18 enforces non-overlap **natively**; the transaction-time box
  notes Postgres has **no** native system-versioning, so that axis is ours to build. We show
  the gap rather than hiding it.
- Invariant R4: **supersession must cascade, not just annotate.** Fowler's warning that
  bitemporal history alone isn't enough — decisions that *cited* an invalidated decision must
  be re-evaluated. That is precisely the seeded Solstice SPF case.

---

## 7. `cross-brand-learning.mmd` — the abstraction boundary

**Argument:** cross-brand learning is a permissions problem and a judgment problem before it
is a retrieval problem.

**Look at:** the red **"NEVER crosses the boundary"** box — raw records, supplier names, unit
costs, contract terms. Only a ratified, de-identified pattern moves between tiers.

**The detail that matters:** the **context-difference panel**, drawn as a mandatory stage
rather than a nice-to-have. It carries the pattern, the conditions under which it held, **what
did not transfer**, the evidence strength (`n=1`), and a recommendation that explicitly
declines to endorse copying. The note states the reasoning: a system that says *"Brand A did
X, so do X"* is actively harmful, because the failure mode of cross-brand learning is
cargo-culting.

---

## 8. `human-in-loop.mmd` — where humans are mandatory

**Argument:** the AI/human boundary is drawn by *consequence*, not by capability.

**Look at:** the left column (autonomous) is all read-only and reversible. The right column
(gated) is everything that writes to authoritative memory or carries legal risk. The dotted
edge between them is labelled *"never crosses unaided."*

**The details that matter — the four design rules at the bottom:**
1. Ratification must cost **seconds, not minutes**, or nobody does it and memory goes stale.
2. Route to a **person**, never a queue.
3. **Silence is not consent** — and the diagram cites the seeded counter-example verbatim:
   *"no response from Legal; proceeded to print."* That is the failure we must not automate.
4. Show the cost of not ratifying, so the queue has visible consequences.

Also note the *"detect contradictions"* row sits on the autonomous side while *"adjudicate a
contradiction"* sits on the human side. The system flags; it does not decide.

---

## 9. `security.mmd` — permissions and injection

**Argument:** permission-awareness and injection-resistance are **orthogonal** requirements.
Solving one does not solve the other — EchoLeak (CVE-2025-32711) proved a permission-correct
system can still exfiltrate.

**Look at:** the diagram is in four parts — propagation (A), threat model (B), controls that
work (C), and **controls that do not work (D)**. Section D is unusual in an architecture
diagram and is there deliberately.

**The details that matter:**
- Willison's **lethal trifecta**: Think9 Brain has legs 1 and 2 by construction, so the
  posture reduces to controlling leg 3 — **egress**.
- The Slack AI case is drawn in because we ingest Slack, and because **Slack classified the
  retrieval scope as "intended behavior."** The risk cannot be outsourced to the platform.
- The red box: injection-detection classifiers as a *primary* control do not work.
  Willison — *"95% is very much a failing grade."* Anthropic's own data — 0.1% attack success
  single-attempt rising to **5–6% after 100 adaptive attempts**, with the explicit conclusion
  that model-layer protection *"can't stand alone."*
- The closing box states our position plainly: **CaMeL demonstrates provable resistance at
  ~7 points of task success (77% vs 84% on AgentDojo). We limit blast radius; we do not claim
  immunity.**

---

## 10. `deployment.mmd` — how it runs

**Argument:** a monolith now, with the extraction seams identified and each given a *trigger*.

**Look at:** the *"What becomes a service later"* section. Four candidate services, each with
the condition that would justify cutting it — not a vague "we'll split it later."

**The details that matter:**
- The closing note explains the monolith choice in operational terms: four services means
  four deploy pipelines, four on-call surfaces, and a distributed transaction across the
  ratification write path, for a system with no proven users.
- Data residency is drawn as a first-class concern: India region by default, with the
  deployment region kept a **configuration parameter** because DPDP's S.16 negative-list model
  is permissive today but Government-restrictable.
- `LLM_MODE=mock` in the dev box — the prototype runs deterministically with no API key, so
  tests are reproducible and the demo never depends on a network call.

---

## How to read these in a presentation

| Audience | Show |
|---|---|
| **Leadership (5 min)** | `temporal-memory` → `cross-brand-learning` → `human-in-loop` |
| **Engineering review** | `architecture` → `retrieval-pipeline` → `agent-orchestration` → `decision-memory` |
| **Security review** | `security` → `data-ingestion` → `deployment` |
| **The single most persuasive one** | `temporal-memory` — it shows a capability no document-search product has |

---

**Next:** [`06-tech-stack.md`](06-tech-stack.md) — every technology choice, with the rejected
alternatives and why.
