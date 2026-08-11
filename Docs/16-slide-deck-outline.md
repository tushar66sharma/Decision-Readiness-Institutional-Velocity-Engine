# 16 — Slide Deck Outline

**Think9 Brain — Decision Velocity & Institutional Memory (Track 3)**
14 slides · 20 minutes presented · 10 minutes Q&A

---

## How to read this document

Each slide specifies:

- **Title** — what goes at the top of the slide
- **Key message** — the one sentence the audience should retain; if a slide has two, split it
- **Visual** — the specific diagram or mockup, by filename where one exists
- **Content** — the actual bullets that appear on the slide
- **Speaker notes** — what you *say*, which is deliberately not what is written

Two production rules. **Never read the slide aloud** — the bullets are the audience's
channel and your voice is a second channel; using both for the same content wastes one.
And **every number on a slide is either from `research/sources.md` with its label, or from
the synthetic prototype data**. There are no invented Think9 figures anywhere in this deck.

**Timing.** Slides 1–5 in six minutes, 6–11 in ten, 12–14 in four. If you are running long,
compress slides 3 and 9 and protect slide 6. Slide 6 is the deck.

---

# SLIDE 1 — Title

**Title:** Think9 Brain
**Subtitle:** A decision layer, not a search layer
**Sub-subtitle:** Track 3 — Decision Velocity & Institutional Memory

**Key message:** This is a proposal about how a 30-brand house decides, not about how it
searches.

**Visual:** Near-empty slide. Centred title. Beneath it, in small monospace, the thesis
line — set small deliberately, so people lean in:

> *Search returns documents. Decisions are not documents.*

Bottom-right, small: **All demonstration data is synthetic.**

**Content**
- Think9 Brain — a decision layer, not a search layer
- Track 3: Decision Velocity & Institutional Memory
- All demonstration data is synthetic. No real or confidential Think9 information is used.

**Speaker notes**

Do not narrate the title. Say the synthetic-data line up front and get it out of the way —
it buys credibility for the next nineteen minutes and it stops someone interrupting at
slide 11 to ask.

> "Everything you'll see today runs on invented data — invented brands, invented people,
> invented suppliers. I have no access to Think9's actual decisions, and I haven't guessed
> at any. What I have built is the *shape* of the problem and a working system against it.
>
> One more thing before I start. There's a claim on this slide in small print, and the
> whole proposal turns on whether you accept it. I'm going to try to prove it in about
> four minutes."

---

# SLIDE 2 — The Problem

**Title:** The same question, researched from scratch, in three brands

**Key message:** The observable symptoms are all failures of *context*, not of access.

**Visual:** A real screenshot of the synthetic meeting note
`2026-07-28-brewhaus-launch-planning.md`, with one paragraph highlighted:

> *"Dev asked whether Think9 had run a range launch before and what happened. Neither of
> us knows."*

Left gutter: five symptom bullets in small grey type. The screenshot dominates. A real
artifact beats an icon diagram here — this is a document that could plausibly exist inside
any Think9 brand next week.

**Content**
- A new brand is about to commit ~₹6L of October media to a 4-SKU simultaneous launch
- A sibling brand ran this experiment in 2025, measured it, and wrote down what happened
- The ABM asking the question joined eight days ago. The brand lead has never worked on
  another brand.
- Action item: *"check for internal precedent by 8 August"* — a human graph traversal
- The symptoms, portfolio-wide:
  - the same question researched from scratch by different brand teams
  - a decision reversed without anyone knowing why it was originally made
  - a new hire defaults to asking a senior person, creating a human bottleneck
  - Brand B repeats an experiment Brand A already ran and abandoned
  - nobody can tell whether a 14-month-old policy is still authoritative

**Speaker notes**

> "This is synthetic, but it's the shape of the thing. Four SKUs, six lakh of media, October
> window. Dev asks the right question — has anyone here done this before? — and the honest
> answer in the room is nobody knows.
>
> Think9 *has* done this. A sibling brand ran exactly this experiment, measured it, and
> learned something specific and conditional about when it works. That knowledge exists in
> the company today. It's just not reachable from where Dev is standing.
>
> His fix is 'ask around for eight days.' And notice the realistic bad outcome isn't that
> he finds nothing. It's that he finds the wrong person, gets a confident answer with no
> conditions attached, and Brewhaus launches into a channel where the one relevant
> condition was never checked.
>
> Every symptom on the left is a version of the same failure. Hold that thought — I'm going
> to argue the obvious diagnosis is wrong."

---

# SLIDE 3 — Why Decision Velocity Breaks at 30+ Brands

**Title:** Thirty brands is not one brand, thirty times

**Key message:** Coordination load scales roughly with the square of brand count, and the
consequences of getting it wrong are documented in the market.

**Visual:** Left — the n(n−1)/2 curve, with 5 / 10 / 30 marked and **435** called out large
at n=30. Right — three small cards: Thrasio (Ch. 11, Feb 2024), P&G (~100 brands shed),
Mensa FY24 (employee costs **+35%** YoY while advertising **−38%**). No company logos; text
cards only.

Label the 435 figure **"our arithmetic, applied to Think9's stated scale"** directly on the
slide. Do not make the audience wonder whether it is a citation.

**Content**
- Brooks (1975): coordination paths scale as **n(n−1)/2**
- 5 brands → 10 paths · 10 → 45 · **30 → 435 pairwise brand-to-brand paths** *(our arithmetic)*
- The centre doesn't face 30× the coordination load of one brand — it faces closer to the square
- The cautionary evidence:
  - **Thrasio** — raised $3B+, valued $10B in 2021, Chapter 11 Feb 2024 with $90M emergency financing
  - **P&G** — the best multi-brand operator in the world spent years *shedding* ~100 brands
  - **Mensa Brands FY24** — employee costs **+35%** YoY while advertising spend fell **38%**
- Organizational debt: *"outdated structures, policies and processes that are no longer advantageous"* — with siloed operations named as a core impediment

**Speaker notes**

> "Two things are happening on this slide and they belong together.
>
> The arithmetic is Brooks, and it's not a statistic, it's just multiplication. Thirty
> brands, four hundred and thirty-five pairwise paths. I've labelled it as ours because I
> don't want it repeated back to me as research.
>
> The three cards are the honest counterweight. Thrasio proved the aggregator synergy thesis
> can invert — three billion raised, ten billion valuation, Chapter 11. P&G, the best
> multi-brand operator on earth, concluded that brand count past a threshold destroys focus
> and spent years shedding around a hundred brands.
>
> Mensa is the one I'd stare at longest, because it shows the signature pathology in
> numbers: employee costs up thirty-five percent while advertising fell thirty-eight. That's
> coordination cost eating marketing budget. That is what this looks like on a P&L before
> anyone calls it a knowledge problem.
>
> I'm not here to argue Think9 shouldn't run thirty brands. I'm arguing that a proposal to
> run thirty brands owes you an explanation of what makes it survivable — and that the
> explanation has to be structural, because willpower doesn't scale as the square."

---

# SLIDE 4 — The Key Insight

**Title:** Search returns documents. Decisions are not documents.

**Key message:** A decision is a temporal object with structure that does not exist in the
source material — so no amount of better retrieval produces it.

**Visual:** The most important slide in the deck; give it the most design attention.

Left: a Slack-thread mock — fragments, an emoji reaction, "let's discuss Monday," no
conclusion. Right: a Decision Card with seven labelled slots — *Problem · Decision ·
Rationale · Alternatives rejected · Assumptions · Owner · Outcome*. Dotted arrows run
left-to-right and **stop short** of the slots they should fill. Only "Decision" gets a
partial fill.

Build in three clicks: thread → card skeleton → failed arrows. The failed arrows are the
argument.

**Content**
- A decision is a **temporal object**:
  - the problem it answered · the choice · the rationale
  - the alternatives rejected — **and why** · the assumptions it rested on
  - the evidence · the accountable person
  - **an outcome that only becomes knowable later**
- None of that structure survives in a Slack thread
- It cannot be retrieved, because it was never there
- It must be **constructed**, **ratified by a human**, and **maintained over time**
- → **At 30 brands the bottleneck is not finding information. It is reconstructing the
  context required to decide.**
- Which makes this an agentic systems problem, not a search problem

**Speaker notes**

Slow right down. Pause after the arrows fail.

> "The obvious diagnosis is 'people can't find things, buy better search.' I think that's
> wrong, and everything after this slide is built to prove it's wrong.
>
> Look at what a decision actually is. Seven components. Now look at what survives in the
> thread on the left. The choice, maybe — sometimes not even that. The rejected alternatives
> are gone. The assumptions are gone, because nobody said them out loud; they were the
> conditions everyone was silently agreeing to. The outcome is somewhere else entirely, in a
> retro three months later that nobody links back.
>
> *(pause on the failed arrows)*
>
> That structure doesn't exist in the source material. So better retrieval cannot produce
> it. You can index that thread perfectly, with world-class embeddings and flawless
> permissions, and it still cannot tell you which alternatives were rejected or which
> assumption the whole thing was resting on.
>
> The structure has to be constructed, ratified by a person, and maintained as it ages. Each
> of those three verbs is a system component, and none of them is search.
>
> That's the whole pitch: **the bottleneck is not access to information, it's reconstructing
> the context required to decide.**"

---

# SLIDE 5 — Think9 Brain

**Title:** Think9 Brain — seven principles, and what each one forecloses

**Key message:** Every architectural choice downstream traces to one of seven principles,
and each principle exists to rule something out.

**Visual:** Seven rows. Left column: the principle. Right column, in muted red: what it
rules out. The right column is what makes this slide worth showing.

**Content**

| Principle | What it rules out |
|---|---|
| **P1** Decisions are first-class typed objects, not chunks | "Just chunk everything and embed it" |
| **P2** Nothing enters authoritative memory without a named human owner | An unattended pipeline that becomes confidently wrong at scale |
| **P3** Memory is bitemporal — valid time *and* transaction time | "Sort by last modified" as a theory of truth |
| **P4** Permissions are a query predicate, never a prompt instruction | "The system prompt tells it not to reveal restricted content" |
| **P5** Deterministic where possible; a model only where judgment is required | A model call in the permission path |
| **P6** Every claim carries provenance; uncited assertions are suppressed | A confident paragraph with a "may contain errors" footer |
| **P7** Cross-brand learning transfers patterns, never records | Brand A's confidential decision appearing in Brand B |

**Speaker notes**

> "Seven principles. I've written what each one *forecloses*, because a principle that
> doesn't rule anything out isn't a principle, it's a value statement.
>
> Three of these will come up again, so I'll flag them now.
>
> Four — permissions in the predicate, not the prompt. That means content you can't see never
> enters a context window at all. It also means a permission failure is a *failing test*
> rather than a prompt-engineering hope, and I'll run those tests in front of you.
>
> Five is the credibility argument for the whole system. Using a model for work a SQL
> predicate does correctly adds latency, adds cost, adds nondeterminism, and *removes
> testability*. Permission filtering, date comparison, supersession traversal, rank fusion,
> citation linkage — all deterministic. The model does query understanding, extraction,
> conflict assessment and writing. That's it.
>
> Two is the one that decides whether this survives eighteen months. Knowledge management's
> historical failure mode is a document graveyard nobody trusts. The mitigation for that is
> not a better model. It's a named human who is accountable for a record."

---

# SLIDE 6 — Example User Journey

**Title:** Day 9: Dev Sharma, Associate Brand Manager, Brewhaus

**Key message:** In three questions, a nine-day-old employee reaches a level of context that
today requires eight days and the right relationships.

**Visual:** The deck's centrepiece. A three-panel storyboard of real prototype screenshots,
in sequence, with the question typed above each and the single most important element
circled:

1. Decision card `dec_002` — circle the **struck-through failed assumption**
2. Generalized learning `gl_001` — circle the **context-difference verdict block**
3. The Solstice temporal validity panel — circle **"superseded 203 days earlier"**

Beneath, a thin timeline: `Day 1 — joins` → `Day 8 — asks a question nobody can answer` →
`Day 9 — three queries` → `Day 9 — decision made with context`.

**Content**
- **Q1 — "Why did we stop using Meridian Botanicals?"**
  → 3 alternatives with rejection reasons · dual-sourcing rejected *at that volume*, revisit
  above 40k units/month · the assumption that failed: 21 days quoted, **45 delivered** →
  12-day stockout, launch deferred two months
- **Q2 — "Has another Think9 brand launched multiple SKUs at once?"**
  → a **de-identified, human-ratified pattern**, not another brand's record · evidence
  strength **low, n=1** · what did *not* transfer · **2 of 4 conditions fail for Brewhaus,
  and 1 points the other way**
- **Q3 — "Is that decision still valid?"**
  → a live claims conflict on a different brand · **flagged, not adjudicated** · routed to
  Legal by name
- Same three questions today: days of asking around, and the likely failure is a confident
  answer with the conditions stripped off

**Speaker notes**

This slide earns the rest of the deck. Do not rush it.

> "Dev, day nine. Three questions.
>
> First — why did we drop that supplier. He gets a decision, not a document. Three
> alternatives with the reason each was rejected. And look at the second one: dual-sourcing
> wasn't wrong, it was rejected *at that volume*, with an explicit trigger to revisit above
> forty thousand units a month. That sentence is the difference between an archive and a
> decision system — it tells you the condition under which the answer changes.
>
> Then the circled part. The original decision rested on a stated assumption: twenty-one day
> quoted lead time, revisit above thirty. It hit forty-five. Twelve-day stockout, launch
> pushed two months. The decision wasn't *wrong* when it was made — the supplier was twelve
> percent cheaper and the sample passed spec. The assumption failed. A team that can't tell
> those two apart learns the wrong lesson from every reversal it has.
>
> Second question — his actual action item. He doesn't get Vanya's record; he's not on that
> team. He gets a de-identified pattern a named human ratified into the portfolio tier.
>
> And here's what I'd push on hardest: look at what it *refuses* to do. It does not say 'they
> launched one SKU, so launch one SKU.' It says this held under four conditions, two don't
> hold for you, and one points the *opposite* way — quick-commerce rewards range depth,
> which is exactly the brand lead's argument in that meeting. The system isn't taking a
> side. It's telling them which question they're actually arguing about.
>
> Third question is on the next slides, so I'll leave it circled: a pack claim approved
> against a policy that had been superseded two hundred and three days earlier. Different
> brand, different team, nobody had noticed.
>
> Today, all three of those are 'ask around for a week.'"

---

# SLIDE 7 — System Architecture

**Title:** Five layers, one deployable — and where the filters live

**Key message:** The architecture is unremarkable except in one place, and that place is
where most systems like this quietly fail.

**Visual:** `diagrams/architecture.mmd` as the main image, with `diagrams/retrieval-pipeline.mmd`
inset bottom-right. Animate a red ring onto the "permission + temporal predicates pushed
inside each retriever's SQL" node as you reach it.

**Content**
- **Sources** → **Ingestion** → **Memory** → **Retrieval** → **Agent layer**
- MVP ships as one deployable — a modular monolith with extraction seams marked, not taken
- Postgres 18 + pgvector + Postgres FTS. Relational graph edges traversed with recursive
  CTEs — **no graph database in the MVP**
- Parallel retrieval — lexical, dense, structured — fused with **Reciprocal Rank Fusion**
- **Permission and temporal predicates run inside each retriever's SQL, not after fusion**
- Why not vectors alone:
  - **BEIR**, zero-shot, 18 datasets: DPR averages **−47.7% vs BM25**; only BM25 + cross-encoder reaches **+11%**
  - **Azure**, keyword queries: vector **11.7** vs keyword **79.2**
  - Supplier codes, SKU IDs and clause numbers are exactly where dense retrieval collapses

**Speaker notes**

> "Five layers, one deployable. Boring on purpose — I'd rather spend the novelty budget on
> the memory model than on the topology.
>
> Two choices I'll defend.
>
> No graph database. The traversals we need — supersession chains, evidence fan-out, two-hop
> precedent — are shallow and bounded. `WITH RECURSIVE` already solves them. Adding Neo4j
> means an operational component, a second consistency domain, and a sync pipeline, to solve
> a problem Postgres solves. It's a Phase 3 decision point, not a Phase 1 one.
>
> Not vectors alone, and this is the citation that matters most. BEIR is independent academic
> work — ten systems, eighteen datasets, strict zero-shot. Dense passage retrieval averages
> forty-eight percent *below* BM25. Only BM25 plus a cross-encoder reranker gets you to plus
> eleven. Microsoft's own numbers show the shape: on keyword queries, vector scores eleven
> point seven where keyword scores seventy-nine point two.
>
> Think9 has thirty-plus brands, each with SKUs, supplier names and campaign codenames that
> no public embedding model ever trained on. That's the exact out-of-distribution regime
> where dense-only retrieval collapses — and it doesn't degrade gracefully, it fails
> confidently.
>
> *(ring the node)* And this is the one non-obvious detail. The permission and time filters
> live *inside* each retriever's SQL. If you post-filter an approximate-nearest-neighbour
> result set, you silently destroy recall — and you won't notice, because it fails by
> returning fewer good answers, not by throwing an error."

---

# SLIDE 8 — Agentic Workflow

**Title:** Eight nodes, an explicit state machine — and the deterministic/LLM boundary

**Key message:** It is a state machine, not a free-roaming agent loop, and only four of
eight nodes touch a model.

**Visual:** `diagrams/agent-orchestration.mmd`, colour-coded — green deterministic, purple
LLM, orange human gate. Beside it, the boundary table, abbreviated to six rows. Optionally
overlay a real trace strip screenshot from the prototype showing node 7 self-skipping.

**Content**

| Concern | Implementation |
|---|---|
| Permission filtering | **Deterministic SQL** — correctness is binary and must be testable |
| Temporal validity (`as_of`) | **Deterministic SQL** — date comparison needs no inference |
| Supersession traversal | **Deterministic recursive CTE** — a graph walk, not judgment |
| Rank fusion (RRF) | **Deterministic arithmetic** — a published formula |
| Citation linkage | **Deterministic ID mapping** — must never be hallucinated |
| Query understanding · extraction · conflict assessment · synthesis | **LLM** — genuine ambiguity and judgment |

- Contradiction handling: **deterministic code finds candidate pairs; the model only
  assesses whether the conflict is genuine** — the expensive step runs on a handful of
  candidates, not the corpus
- Write-path agents (ingestion, extraction, generalization) run async and **always terminate
  at a human ratification queue**
- **Abstention is a first-class outcome:** *"I don't have enough evidence, here is who would
  know"*

**Speaker notes**

> "Eight nodes in an explicit state machine, not a free-roaming loop. The workflow is a known
> DAG with one conditional branch. A deterministic orchestrator buys reproducible traces,
> testable transitions, bounded cost, and clean human interruption — and I don't need a
> framework to express eight nodes. It's written so migrating to one later is mechanical.
>
> The table is the credibility argument. Four of the eight nodes touch a model. Permission
> filtering doesn't. Date comparison doesn't. Supersession traversal doesn't. Citation
> linkage absolutely doesn't — that's the one that must never be generated.
>
> Look at the contradiction row specifically. SQL finds candidate pairs — same entity,
> overlapping validity, differing outcome. The model only assesses whether a pair genuinely
> conflicts. That keeps the expensive nondeterministic step on a small candidate set rather
> than over the whole corpus, and it means the detection step is testable even though the
> assessment step isn't.
>
> Last bullet matters more than it looks. Abstention is a *feature*. In a system whose entire
> value proposition is trustworthiness, an honest 'I don't know, ask Priya' is worth far more
> than a confident fabrication — and it's cheaper to recover from."

---

# SLIDE 9 — Institutional + Temporal Memory

**Title:** The decision the search engine found — and that's why it failed

**Key message:** Bitemporality is not a timestamp; it is the difference between "retrievable"
and "authoritative," and no document-search product models it.

**Visual:** The two-axis supersession timeline from `diagrams/temporal-memory.mmd`, redrawn
at presentation scale with the seeded chain:

```
 Apr 2024 ──── Claims standard v1 ──── 29 Jun 2025 │ 30 Jun 2025 ──── v2 ────►
                ingredient-level OK    SUPERSEDED   finished-formulation REQUIRED
                                                    SPF: in-vivo only

                       19 Jan 2026 ▼  pack copy approved — citing v1
                                      ✗ 203 days after supersession
```

**Content**
- Every record carries **valid time** (when it governed the business) and **transaction time**
  (when Think9 believed it). Both are query axes.
- Fowler's naming — *actual* / *record* time — used in the UI, because "valid/transaction"
  confuses non-engineers
- Records are **immutable**. A revision writes a new record that supersedes the prior one.
  **supersedes** (predecessor becomes inactive) is distinct from **amends** (predecessor
  stays active, refined) — one boolean can't express that
- **PostgreSQL 18 `WITHOUT OVERLAPS`** makes "no two authoritative decisions may overlap in
  valid time for the same scope" a **database constraint**, not application logic
- **Stated honestly:** Postgres gives us valid time natively and **nothing** for transaction
  time. That axis is ours to build.
- Temporal filtering happens **in retrieval**, never in the prompt — handing a model both the
  superseded and the active record is textbook inter-context conflict, which models handle
  unreliably

**Speaker notes**

This is the emotional peak of the deck. Take the pause.

> "January this year, Solstice locks pack copy: 'clinically proven SPF 50 protection.' The
> brand lead did the responsible thing — looked up the Think9 claims standard, found that
> ingredient-level evidence is acceptable, checked the concentrations matched, signed off.
> Every step of that is correct behaviour.
>
> She read the April 2024 standard. It was replaced in June 2025. She approved that copy two
> hundred and three days after the document she relied on stopped being true.
>
> *(pause)*
>
> Now ask how a search engine helps. She searched. She **found** the document. Finding it was
> the failure. The document doesn't know it's been replaced, and a search index has no
> concept of 'retrievable but no longer authoritative.'
>
> And recency ranking doesn't save you, before anyone suggests it. Version one isn't old and
> scruffy-looking. It's a clean, confident, well-written legal standard that happens to be
> superseded. It looks *more* authoritative than the thing that replaced it.
>
> Under version two an SPF number requires in-vivo testing on the finished formulation. There
> is no ingredient-level route. That pack went to print on the fifth of February.
>
> The system marks the decision disputed, cites both sides, and routes it to Legal by name.
> It does not tell you the claim is unlawful — that's a legal judgment with real exposure
> attached. **Flag, never adjudicate.**
>
> It also finds the second-order failure: version two shipped with a transition obligation to
> re-review old pack copy, and that obligation is marked not fully executed. This isn't one
> bad meeting. It's a control that silently didn't run, and this is the first time anyone
> could see it.
>
> One honest note on the last bullet, because a database person will ask. Postgres 18 gives
> us valid time natively — the non-overlap constraint is real and it's why we target 18. It
> gives us nothing for transaction time. Anyone telling you Postgres does bitemporal out of
> the box is wrong. We build that axis, and we say so."

---

# SLIDE 10 — Cross-Brand Learning + Security

**Title:** Patterns cross the boundary. Records never do.

**Key message:** Cross-brand generalization and permission enforcement are the same
architectural problem viewed from two sides — and per-user scoping alone structurally
forbids the first.

**Visual:** Split slide.
Left — `diagrams/cross-brand-learning.mmd`, with the ratification gate emphasised.
Right — `diagrams/security.mmd`, with the chunk-level ACL projection node emphasised.
A single vertical rule between them labelled **the boundary**.

**Content**

**Transfer**
- Brand A decision → outcome recorded → generalization proposed (identifiers stripped,
  claim reduced to a pattern + the conditions under which it held, confidence graded by
  evidence strength) → **human ratification, no exceptions** → portfolio tier
- Brand B receives the pattern **plus a context-difference panel** — and the system declines
  to recommend copying when differences are material
- Szulanski (1996), 271 transfers across 8 companies: barriers are **absorptive capacity,
  causal ambiguity, arduous relationships — not motivation**

**Security**
- Source ACLs captured at ingestion → normalized to relation tuples at **group grain** →
  **projected onto every chunk row** → enforced as a join predicate. ACL ingestion fails →
  content is **not indexed**. Fail closed.
- **Permission leakage must be zero — a hard gate in the build**
- Injection, honestly: every ingested document is attacker-authorable. The synthesis node has
  **no tools and no network egress**; the UI does not auto-render outbound links or images.
- **We limit blast radius. We do not claim immunity.**
- Semantic retrieval removes the obscurity that legacy over-permissioning relied on →
  **permission hygiene is week 1, not week 12**

**Speaker notes**

> "These are on one slide because they're the same boundary seen from both sides.
>
> Szulanski's study is the most important research finding in this proposal. Two hundred and
> seventy-one best-practice transfers, eight companies. The prevailing assumption was that
> people don't share because they're unwilling. That's not what he found. The barriers were
> the recipient's absorptive capacity, causal ambiguity — nobody can articulate *why* it
> worked — and an arduous relationship between the two teams.
>
> A system that only fixes distribution fixes none of the three. Capturing rationale attacks
> causal ambiguity directly. Delivering a pre-abstracted pattern with its conditions attached
> attacks absorptive capacity. Naming two people worth twenty minutes attacks the third.
>
> That's why the context-difference panel exists. A system that says 'Brand A did X, so do X'
> is actively harmful — it launders an n-of-one result into a rule. A system that says 'Brand
> A did X under these conditions, which differ from yours in these ways' is decision support.
>
> On the right — the detail I'd check first in anyone else's design. Chunking silently drops
> ACLs unless you explicitly project them onto every chunk row. Microsoft documents this for
> Azure AI Search. It's where most home-grown RAG leaks, and the leak is invisible because
> nothing errors.
>
> And I want to be plain about injection. It isn't solved. Slack AI was demonstrated leaking
> private-channel data through exactly this route in 2024, and Slack's response was that the
> retrieval scope was intended behaviour — so we can't outsource this risk to our source
> platforms. Private data access plus untrusted content exposure plus external communication
> is the lethal trifecta; we have the first two by construction, so our posture reduces
> largely to controlling egress. No tools on the synthesis node, no network, no auto-rendered
> links or images.
>
> Last bullet, and it's the one that will surprise leadership: turning on semantic retrieval
> makes existing over-permissioning *visible*. Security through obscurity was quietly
> load-bearing, and this removes it. That's why permission hygiene is week one."

---

# SLIDE 11 — Prototype

**Title:** It runs. Here's what it proves — and what it doesn't.

**Key message:** Three claims, three demonstrations, one hard gate — and an explicit list of
what is out of scope.

**Visual:** Left — a screenshot grid of the four demo beats. Right — the pytest output panel
from `tests/test_permissions.py`, legible at presentation size.

**Content**
- **Stack:** Python 3.12 + FastAPI · PostgreSQL 18 + pgvector + FTS · hand-rolled state
  machine · server-rendered UI, no build step · Docker Compose · pytest
- **Deterministic offline mode by default** — tests are reproducible and the demo runs with
  no API key
- **Synthetic corpus:** 3 brands, 11 documents, 8 ratified decisions, 2 generalized learnings
  — deliberately seeded with one supersession chain, one transferable learning, one genuine
  contradiction, one permission-restricted record
- **Three demos, three distinct claims:** reconstruction · cross-brand precedent with a
  context-difference panel · temporal validity
- **Permission enforcement as an automated test, not a claim** — leakage must be **zero**,
  hard gate
- **Evaluation:** golden set measuring Recall@k, Precision@k, MRR, citation coverage,
  faithfulness, **temporal correctness**, contradiction detection rate, permission leakage
- **Explicitly out of scope:** real Slack/Drive/Notion connectors · SSO · production auth ·
  multi-tenancy · the full agent set · fine-tuning · horizontal scale

**Speaker notes**

> "The prototype deliberately does *not* try to be all of Think9 Brain. It builds the smallest
> thing that proves the three non-obvious claims, and it's explicit about the rest.
>
> One design choice worth calling out: offline mode is the default. The retrieval, the
> permission logic, the temporal resolution and the fusion arithmetic are all deterministic,
> so the tests are reproducible and the demo runs with no network. That's also an honesty
> device — it means what you saw is the *system* working, not a good model day.
>
> The evaluation list has one line that isn't standard: **temporal correctness**. Does an
> as-of query return the record that was authoritative *then*? Nobody measures that because
> nobody models it. It's our differentiator, so it's the thing we test hardest.
>
> And permission leakage is zero as a hard gate. Not a target. The build fails.
>
> The out-of-scope list is there because a proposal that claims everything works has told you
> nothing. Connectors, SSO, multi-tenancy, scale — those are real work and they're not done."

---

# SLIDE 12 — Expected Impact

**Title:** A measurement model, not an ROI number

**Key message:** We give Think9 the instrument and the named variables; Think9 supplies the
baseline — because the alternative is repeating a statistic you can falsify from your phone.

**Visual:** The model as an equation with **visibly empty value boxes**. Every variable named,
every slot blank, each with its measurement method. Then a small red-bordered panel: *Claims
we investigated and refused to use.*

Do not put a single filled-in number in the value column. The empty boxes are the message.

**Content**

**The KPI schema — Bain's four dimensions of decision effectiveness**
**quality · speed · yield · effort** — effort is the most under-instrumented and the easiest
for this system to demonstrably reduce.

| Variable | Symbol | How Think9 measures it | Value |
|---|---|---|---|
| Decisions per brand per month | `D` | Ratified records, by brand | ☐ |
| Median question → sufficient context | `T_ctx` | Instrumented in-product + a pre-deployment baseline survey | ☐ |
| Rework rate — decisions revisited for missing context | `R` | Supersessions tagged *cause: context gap* | ☐ |
| Repeat-experiment rate across brands | `X` | Duplicate-experiment detection across the portfolio | ☐ |
| Time to first independent decision, new joiner | `T_ramp` | HR + first ratified record as author | ☐ |
| Precedent reuse rate | `P` | Queries where retrieved precedent is cited in the resulting decision | ☐ |
| Fully-loaded decision-hour cost | `C` | Finance | ☐ |

**The counting rule:** only count decisions where the retrieved context **demonstrably
changed the choice or the timeline.** Everything else is self-congratulation.
**Measure the baseline in week 1, before deployment. Otherwise there is no *before*.**

**What the research does support (directional, not a Think9 forecast)**
- **McKinsey** (n=1,259): fast decision-makers **1.98× more likely** to also report high quality
- **Bain** (~800 companies): top-quintile decision performers show TSR roughly **6pp** higher
- **Eisenhardt (1989):** fast decision makers used *more* information and generated *more*
  alternatives, not fewer
- **Boundary condition we state rather than hide** — Judge & Miller (1991): decision speed
  associated with higher performance ***only in high-velocity environments***. India's D2C
  consumer market qualifies.

**Claims we investigated and refused to use** *(red panel)*
- ✗ "2.5 hours/day searching" — broken citation chain to a 1998 paper that doesn't contain it
- ✗ "95% correlation with financial performance" — Bain said 95% **confidence level**
- ✗ "$5.7M lost per 1,000 knowledge workers" — misattributed to the wrong study
- ✗ "8 months to productivity" — vendor survey, undisclosed sample and methodology
- ✗ "50–70% of KM initiatives fail" — no primary source located

**Speaker notes**

> "This is where a deck normally shows you a number, and I'm going to explain why there isn't
> one — because the explanation is worth more than the number would be.
>
> Look at the red panel. Every one of those is standard on this exact slide in this exact kind
> of pitch. Two and a half hours a day searching traces through a broken citation chain to a
> 1998 conference paper that doesn't contain the claim — IDC's own later research says about
> an hour. The ninety-five percent correlation is Bain saying ninety-five percent *confidence
> level*: a significance threshold, not a coefficient.
>
> If I put those up and one of you knows the source, you're entitled to discount everything
> else I've said today. A proposal that repeats a broken statistic invites exactly that.
>
> So: a measurement model with named variables and empty boxes. You populate them. I've given
> you the measurement method for each one, and I've adopted Bain's four dimensions as the
> schema because it's the decomposition that's actually researched — quality, speed, yield,
> effort. Effort is the one nobody instruments and the one this system most obviously moves.
>
> Two things I'd hold you to. The counting rule: only count a decision if the retrieved
> context demonstrably changed the choice or the timeline. And measure the baseline in week
> one, before anything is deployed — otherwise in ninety days there's no *before* and we'll
> be arguing about vibes.
>
> What the research *does* support is directional, and it answers the obvious objection: isn't
> fast decision-making just reckless decision-making? McKinsey, twelve fifty-nine
> respondents: fast decision-makers were **1.98 times more likely** to also report high
> quality. Bain: six percentage points of TSR for the top quintile. Eisenhardt found the fast
> firms used *more* information and generated *more* alternatives.
>
> Speed and quality are complements, and the mechanism is real-time information availability —
> which is precisely what a continuously-current context layer provides. And one boundary
> condition I'll state rather than bury: Judge and Miller found that speed helps performance
> **only in high-velocity environments**. Indian D2C qualifies. I'd rather name the condition
> than have you find it."

---

# SLIDE 13 — 30-Day MVP

**Title:** Narrow and deep. Four weeks, four exit criteria.

**Key message:** Each week ends on a measured gate, not a deliverable — and week 1 starts
with permission hygiene, before anything is indexed at scale.

**Visual:** Four-week Gantt. Each bar carries its **exit criterion** in bold beneath it.
Overlay a red vertical line at the end of week 1 labelled **HARD GATE — zero leakage**.

**Content**

| Week | Scope | **Exit criterion** |
|---|---|---|
| **1** | One brand, one domain, one source. Schema, bitemporal store, permission-aware retrieval. **Permission-hygiene audit runs first.** | **Zero permission leakage on the golden set. Hard gate.** Baseline metrics captured. |
| **2** | Extraction + ratification: provisional → active pipeline and the review queue | **Extraction precision measured against a human-labelled golden set** + ≥20 decisions ratified by real named owners |
| **3** | Temporal + contradiction: supersession chains, `as-of` queries, candidate detection | **Temporal correctness on the golden set**, and the system detects a seeded contradiction the team did not tell it about |
| **4** | Second brand + cross-brand generalization | **A ratified generalized learning retrieved by a user in brand 2, with a context-difference panel, and no leakage of brand 1's confidential record** |

- **Sequencing principle: narrow and deep, never broad and shallow**
- **Buy the substrate, build the differentiator** — connectors, ACL sync and incremental
  crawling are the unglamorous 70% with no defensibility in them

**Speaker notes**

> "Four weeks, and every week ends on a measured gate rather than a deliverable, because 'we
> built the thing' isn't evidence the thing works.
>
> Week one is one brand, one domain, one source. Not thirty brands. And the permission-hygiene
> audit runs *first*, before anything is indexed at scale, for the reason on slide ten:
> semantic retrieval makes existing over-permissioning visible, and you'd much rather discover
> that in week one on one brand than in week six across the portfolio.
>
> Week two's exit criterion is the one I'd actually watch. Twenty decisions ratified by real
> named owners — not a demo, real records, real accountability. If we can't get twenty people
> to spend five minutes each approving a record about their own decision, that's the signal
> the programme is going to fail, and we'd learn it on day fourteen for very little money.
>
> Week four is the second brand, because the transfer boundary is the one thing you cannot
> validate with a single brand. One brand can't prove you didn't leak.
>
> The failure mode I'm steering around is connecting thirty sources in week one, producing
> mediocre extraction across all of them, and burning trust before anyone has a reason to
> ratify anything. Trust is the scarce resource in this programme and it's spent much faster
> than it's earned."

---

# SLIDE 14 — Closing

**Title:** If the problem were "we can't find things," buy Glean and stop.

**Key message:** The gap is not "decisions as objects" — that exists — it is the conjunction
of four properties, and that conjunction is the entire bet.

**Visual:** Top half — the four-property conjunction as four interlocking blocks, with a
small competitive matrix beneath showing that named products satisfy some and none satisfy
all. Name **Glean, M365 Copilot, Cloverpop, Aera, ADR tooling, Graphiti** explicitly.
Bottom half — the closing line, large:

> **Search returns documents. Decisions are not documents.**

**Content**

**What we tested and what falsified**
- We tested the claim that "decisions as first-class objects" is an unmet gap. **It is not.**
  - **Cloverpop's Decision Bank** captures *"what was decided, why, by whom, and what
    happened,"* weighs alternatives, documents a Decision Graph
  - **Aera's Decision Data Model** *"captures all the decisions made in your organization,
    along with their context, actions taken, and outcomes"*
  - **ADRs** have modelled context / decision / status / consequences with explicit
    supersession since 2011
- Claiming novelty there would be false, and a technical reviewer would know

**The corrected — narrower, therefore stronger — thesis: the conjunction of four**
1. Decisions **derived from artifacts people already produce** — Cloverpop is workflow-first;
   Think9's decisions already happened informally and nobody will retroactively fill a form
2. **Bitemporal validity and supersession** — not documented for either
3. Retrieved under **existing enterprise permissions**
4. **Generalized across sibling brands** — which strict per-user scoping structurally forbids

→ **No product we could identify satisfies all four.** "Could identify," not "does not
exist" — a stealth or recent launch wouldn't surface.

**Build vs buy, plainly**
- If the problem were *"we can't find things,"* **buy Glean and stop.** Glean is a strong
  permission-aware retrieval substrate with a real developer surface — but its indexed unit
  is a **document**, and nothing in its documented model represents a rejected alternative, a
  failed assumption, or supersession-by-a-later-decision.
- **Buy the substrate** — connectors, ACL sync, incremental crawling: the unglamorous ~70%
- **Build the ~25% that is 100% of the defensibility** — the extraction and ratification
  pipeline, the bitemporal supersession layer, the cross-brand transfer boundary

**How this fails — named, not hidden**
1. Extraction precision too low to be trusted
2. Nobody ratifies, so the memory goes stale
3. Adoption never reaches critical mass

**Speaker notes**

Close on honesty. It is the most persuasive thing in the deck.

> "I want to end by telling you what's wrong with my own proposal.
>
> I started with the thesis that decisions-as-first-class-objects is an unmet gap. Research
> falsified that. Cloverpop's Decision Bank captures what was decided, why, by whom, and what
> happened. Aera's Decision Data Model does something adjacent for operational decisions.
> Engineering has had architecture decision records since 2011, with explicit supersession.
> If I'd stood here and claimed novelty, someone in this room would have known.
>
> So the thesis got narrower, and narrower is stronger. The gap is the **conjunction**.
>
> Decisions derived from artifacts people already produce — because Cloverpop is workflow-
> first: a decision enters the Bank because someone ran a Cloverpop workflow. Think9's
> decisions already happened, informally, in a Slack thread on a Tuesday, and nobody is
> going back to fill in a form.
>
> Bitemporal validity and supersession — which is slide nine, and neither product documents it.
>
> Under existing enterprise permissions.
>
> And generalized across sibling brands — which is the one that's genuinely hard, because
> strict per-user scoping *structurally forbids* it. Copilot's permission model is the best in
> the industry and it is exactly correct as security. It also means a new brand lead can never
> query institutional patterns from content they were never granted — not even aggregated, not
> even de-identified. That's the capability a thirty-brand house needs most.
>
> I say 'no product we could identify.' Not 'no product exists.' A stealth launch wouldn't
> surface.
>
> And the honest recommendation: if Think9's problem is that people can't find things, buy
> Glean and stop, and I'd tell you that in a meeting with nothing to sell. Buy the substrate.
> Build the twenty-five percent that's a hundred percent of the moat.
>
> Three ways this fails, and I'd rather name them than have you find them. Extraction isn't
> precise enough to be trusted. Nobody ratifies, so it becomes another document graveyard.
> Or adoption never reaches critical mass. Two of those three are people problems, not
> technology problems — which is why ratification is embedded in rituals that already exist
> rather than being a new destination people have to remember to visit.
>
> *(final line)*
>
> Search returns documents. Decisions are not documents. Dev Sharma didn't need a better
> search box on his ninth day. He needed the context required to decide. Thank you."

---

## Appendix slides — hold in reserve for Q&A

| # | Trigger question | Contents |
|---|---|---|
| A1 | *"Why not a 1M-token context window?"* | Context rot — recall degrades as the window fills, so irrelevant chunks actively dilute attention on relevant ones. Also solves neither permissions nor temporality. |
| A2 | *"Why not a knowledge graph / GraphRAG?"* | GraphRAG-Bench: graph RAG *"frequently underperforms vanilla RAG on many real-world tasks."* Microsoft's own LazyGraphRAG reports indexing at ~0.1% of full GraphRAG cost — effectively conceding eager graph indexing was economically indefensible. Revisit as a Phase 3 decision point. |
| A3 | *"Why not Graphiti for the temporal layer?"* | Closest off-the-shelf match and we'd otherwise adopt it. It backs onto Neo4j / FalkorDB / Neptune, **not Postgres** — adopting it splits the source of truth across two consistency domains and forfeits PG18's `WITHOUT OVERLAPS`. Its four-timestamp edge model remains our design template. Evaluated and rejected, with reasons. |
| A4 | *"Full competitive matrix?"* | The nine-product table from `research/sources.md` §2a — unified search, permission-aware, decisions-as-objects, temporal/supersession, cross-brand generalization. |
| A5 | *"How do you know retrieval is any good?"* | The golden set and the eight evaluation metrics, including temporal correctness and zero-leakage as a hard gate. Plus: never select a memory vendor on published benchmarks — the same system scores 84%, 58–66% and 75% across three publications depending on who ran the evaluation. Run it on Think9's own corpus. |
| A6 | *"DPDP compliance?"* | PII detection at ingestion, configurable redaction, data residency for an India-based operator, documented retention and erasure paths. Stated caveat: every primary Government of India URL returned 403 to automated fetching, so section numbering must be confirmed against the gazette before client-facing use. Nothing in this deck is legal advice. |
| A7 | *"What does week 1 actually look like?"* | Day-by-day week-1 plan, the permission-hygiene audit scope, and the baseline instrumentation captured before deployment. |
