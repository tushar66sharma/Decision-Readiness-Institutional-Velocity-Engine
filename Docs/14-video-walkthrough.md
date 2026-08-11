# 14 — Video Walkthrough

**Think9 Brain — Decision Velocity & Institutional Memory (Track 3)**

---

> # ⚠ NO VIDEO HAS BEEN RECORDED.
>
> **This document is the script and the production instructions for recording one. It is
> not a transcript, not a companion to an existing recording, and there is no video file
> in this submission.**
>
> If you are looking for a link, there isn't one. Nothing in this repository should be
> read as implying a recording exists. If a video is produced later, it will be recorded
> **from** this document, and this notice must be replaced with the actual link at that
> point — not before.
>
> Everything below — timestamps, narration, screen directions — describes the video that
> *would* be produced. Treat every timestamp as a target, not a record.

---

## Production summary

| Item | Value |
|---|---|
| Target runtime | **10:00** (hard ceiling 11:00) |
| Format | Screen recording with voice-over; no talking head required |
| Narration | ~1,250 words at ~125 wpm. Slower than feels natural. Resist speeding up. |
| Data | 100% synthetic. Brands, people, suppliers, events are invented and labelled as such. |
| Recording mode | `LLM_MODE=mock` — deterministic, reproducible, no network dependency mid-take |

**Take strategy.** Record in **five segments** split at 00:00, 02:15, 04:00, 07:00, 09:00.
Segment boundaries are chosen so each begins on a full-screen diagram or slide, which
makes a cut invisible. Do not attempt a single continuous take; the 04:00–07:00 live
prototype segment will need retries and you do not want to re-record the opening each time.

---

## Recording setup

### Display and capture

| Setting | Value | Why |
|---|---|---|
| Capture resolution | **1920×1080, 30fps** | Universally playable. 4K downscales to mush on compressed playback and triples the file. |
| Display scaling | **150%** on a 1080p logical desktop | Effective 1280×720 of content. This is the single biggest legibility decision in the whole production. |
| Browser zoom | **125%** on top of that, and verify | Body text should measure ~22–24 px on the captured frame. If you cannot read it comfortably on a phone at arm's length, it is too small. |
| Terminal font | **18 pt minimum**, high-contrast light-on-dark | The pytest output at 08:00 must be readable without pausing. |
| Diagram rendering | Export `.mmd` files to **PNG at 2× scale**, full-screen | Never screen-record a Mermaid file scrolling in an editor. |
| Cursor | Enable click highlighting; disable the giant novelty cursor | Viewers need to follow the pointer, not be startled by it. |

### Hygiene checklist — every take

- [ ] Notifications off. Slack, mail, calendar, OS banners — all of it.
- [ ] Browser: clean profile, no bookmarks bar, no extension icons, no other tabs visible.
- [ ] Window title and URL bar show `localhost:8000` — nothing identifying.
- [ ] Audio: recorded separately if possible; otherwise a headset mic, not the laptop array.
- [ ] Record a 10-second silent room-tone clip first for noise reduction in post.

### Tabs and windows, in this order

| Slot | Contents | Used at |
|---|---|---|
| Tab 1 | `prototype/data/corpus/2026-07-28-brewhaus-launch-planning.md`, rendered | 00:00, 09:45 |
| Tab 2 | Think9 Brain UI, **logged in as Dev Sharma** | 04:00–06:00, 08:00 |
| Tab 3 | Think9 Brain UI, **logged in as Kavya Iyer** | 06:00–07:00 |
| Tab 4 | Think9 Brain UI, **logged in as Priya Raghavan** | 08:00 |
| Tab 5 | Ratification queue view (as Priya) | 07:00–08:00 |
| Window B | Terminal, `cd prototype`, `pytest tests/test_permissions.py -v` **pre-typed, not run** | 08:00 |
| Window C | Image viewer with all ten diagram PNGs preloaded in sequence | throughout |

Pre-authenticate every tab. Do not record a login. Do not type a password on camera even
into a mock.

### Resetting demo state between takes

```bash
cd prototype
docker compose down -v      # -v is mandatory: it drops the volume
docker compose up -d
make seed                   # expect: 11 documents · 8 decisions · 2 generalized learnings
```

Then hard-refresh every tab and re-select the persona in each.

**Do not do a partial reset.** The audit log and the ratification queue are append-only
by design. A half-reset leaves records from a previous take visible in the queue at 07:00,
and that is the single most likely way to ruin a good take without noticing until edit.

Budget ~40 seconds per reset. Reset before **every** take of segments 3 and 4.

---

# THE SCRIPT

Timestamps are targets. `[SCREEN]` is what the viewer sees. `[B-ROLL]` names the asset.
Everything else is spoken.

---

## 00:00 — The problem

**[SCREEN]** Tab 1. `2026-07-28-brewhaus-launch-planning.md`, rendered, full width. Scroll
slowly to the "Discussion" section and hold on the highlighted paragraph for the whole
segment. No motion after that — let the words carry it.

**[NARRATION]**

> A meeting at Think9, three weeks ago. Brewhaus — the newest brand — has four SKUs
> formulation-locked for October and about six lakh rupees of media behind the launch. The
> proposal is to launch all four together.
>
> Dev Sharma, the associate brand manager, asks the right question: has Think9 done this
> before, and what happened?
>
> *(pause — let the highlighted line sit)*
>
> "Neither of us knows."
>
> Think9 *has* done this. A sibling brand ran exactly this experiment in 2025, measured
> it, and learned something specific and conditional about when it works and when it does
> not. That knowledge exists inside the company right now. It is simply not reachable from
> where Dev is standing.
>
> His action item is: check for internal precedent by 8 August. A person, assigned to
> traverse the organisation by hand, across brands he has no relationships in, eight days
> into the job.
>
> That is the problem this proposal is about. And I want to be precise about what the
> problem actually is, because the obvious diagnosis is wrong.

**[DIRECTION]** All data shown is synthetic. Put a small persistent `SYNTHETIC DATA`
watermark in a bottom corner from 00:00 to the end. It costs nothing and it removes an
entire category of reviewer doubt.

---

## 00:45 — Think9's scale

**[SCREEN]** Full-screen slide. Left: a 5×6 grid of 30 neutral brand tiles. Right: the
arithmetic, appearing one line at a time.

```
n brands  →  n(n−1)/2 coordination paths
    5     →   10
   10     →   45
   30     →  435
```

**[NARRATION]**

> Think9 is building thirty-plus consumer brands simultaneously. That is not one company's
> problem repeated thirty times.
>
> Brooks gave us the arithmetic in 1975: coordination paths scale as n times n-minus-one
> over two. Five brands, ten paths. Ten brands, forty-five. Thirty brands — **four hundred
> and thirty-five** pairwise paths.
>
> That is our arithmetic applied to Think9's stated scale, not a cited statistic. But the
> shape is not in dispute: a shared centre running thirty brands does not face thirty times
> the coordination load of one brand. It faces something closer to the square.
>
> This is survivable or fatal depending on what you build. Thrasio raised more than three
> billion dollars, was valued at ten billion in 2021, and filed Chapter 11 in February
> 2024 with ninety million in emergency financing. The aggregator synergy thesis can
> invert. And P&G — the best multi-brand operator in the world — spent years *shedding*
> around a hundred brands, keeping the seventy to eighty that made roughly ninety percent
> of sales.
>
> So a proposal to run thirty brands at once owes you an explanation of what makes it
> survivable. This is that explanation.

**[DIRECTION]** Do not show a logo grid of real companies. Neutral tiles only.

---

## 01:30 — The bottleneck

**[SCREEN]** Split screen, built in two moves.
Left, appearing first: a Slack-thread mock — fragments, an emoji reaction, "let's discuss
Monday," no conclusion.
Right, appearing second: a structured Decision Card silhouette with labelled empty slots —
*Problem · Decision · Rationale · Alternatives rejected · Assumptions · Owner · Outcome*.
Then draw dotted arrows from left to right that **fail to land** — each one stops short
against the empty slot.

**[NARRATION]**

> Here is the diagnosis everyone reaches for: people can't find things, so buy better
> search. I think that is wrong, and the demo is built to prove it is wrong.
>
> Search returns documents. **Decisions are not documents.**
>
> A decision is a temporal object. It has a problem it was answering. A choice. A
> rationale. Alternatives that were rejected — and the reason each one was rejected.
> Assumptions it rested on. Evidence that supported it. A person accountable for it. And
> an outcome that only becomes knowable months later.
>
> Look at what survives in the Slack thread. The choice, maybe. Sometimes not even that.
> The rejected alternatives are gone. The assumptions are gone — they were never stated
> out loud. The outcome is somewhere else entirely, in a retro nobody links back.
>
> That structure does not exist in the source material. So no amount of better document
> retrieval produces it, because it is not there to be retrieved. It has to be
> *constructed*, *ratified by a human*, and *maintained over time*.
>
> Which is why this is an agentic systems problem and not a search problem.
>
> **At thirty brands, the bottleneck is not finding information. It is reconstructing the
> context required to decide.**

**[DIRECTION]** The failed arrows are the whole visual argument. Give them a full beat of
silence before the closing line.

---

## 02:15 — Think9 Brain

**[SCREEN]** Title card: **Think9 Brain — a decision layer, not a search layer.** Then the
seven principles as a build, roughly two seconds each.

**[NARRATION]**

> Think9 Brain is a centralized decision-intelligence and institutional-memory layer. Seven
> principles, and every architectural choice downstream traces to one of them.
>
> One — decisions are first-class typed objects, not text chunks. Documents are *evidence
> for* decisions, not the thing being remembered.
>
> Two — nothing enters authoritative memory without a named human owner. Machine-extracted
> decisions are provisional; a person ratifies them. Knowledge management's historical
> failure mode is a document graveyard nobody trusts, and the mitigation is accountable
> curation, not a better model.
>
> Three — memory is bitemporal. Every record knows when it was true of the world *and*
> when we learned it. "What did we believe in March" and "what is authoritative now" are
> structurally different queries.
>
> Four — permissions are enforced in the query predicate, never in the prompt. Content you
> cannot see never enters a context window. A permission failure is a failing test, not a
> prompt-engineering hope.
>
> Five — deterministic wherever possible; a model only where judgment is genuinely
> required. Using a model for work a SQL predicate does correctly adds latency, cost and
> nondeterminism while removing testability.
>
> Six — every claim carries provenance. Uncited assertions are suppressed, not shown with
> a disclaimer.
>
> Seven — cross-brand learning transfers *patterns*, never records. Brand A's confidential
> decision never reaches Brand B. A generalized, de-identified learning does — with an
> explicit statement of how the two contexts differ.

---

## 03:00 — Architecture

**[SCREEN]** **[B-ROLL: `diagrams/architecture.mmd`]** — full screen, then a slow guided
zoom left-to-right across the five layers as each is named.

At 03:30 cut to **[B-ROLL: `diagrams/retrieval-pipeline.mmd`]** and hold.

**[NARRATION]**

> Five layers. Sources — Drive, Slack, meeting transcripts in the MVP, with Notion and the
> structured systems explicitly deferred. Ingestion. Memory. Retrieval. The agent layer.
> Everything inside the box ships as one deployable — a modular monolith with the
> extraction seams marked but not taken.
>
> The retrieval pipeline is where I want to spend the time, because the choice here is
> load-bearing and it is where most systems like this quietly fail.
>
> Plain vector search is not sufficient, and not for hand-wavy reasons. Think9's
> operationally important terms are supplier codes, SKU identifiers, campaign codenames,
> and regulation references. Those are precisely the tokens no public embedding model was
> trained on.
>
> BEIR — an independent academic benchmark, ten retrieval systems across eighteen
> datasets, strict zero-shot — found DPR averaging **forty-seven point seven percent
> below BM25**. Only BM25 plus a cross-encoder reranker gets to **plus eleven percent**.
> Microsoft's own published numbers show the shape of it: on keyword queries, vector search
> scores **11.7** where keyword scores **79.2**. Dense retrieval does not degrade
> gracefully on identifiers. It fails confidently.
>
> So: lexical and dense and structured retrieval in parallel, fused with Reciprocal Rank
> Fusion — chosen because it is score-scale independent and unsupervised, which matters
> when Think9 has zero labelled relevance judgements on day one. And a note on rigour: the
> famous k equals sixty constant was, in the authors' own words, fixed during a pilot
> investigation and never altered. We treat it as a tunable parameter, not scripture.
>
> The critical detail is where the filters live. Permission and temporal predicates are
> pushed **inside** each retriever's SQL — not applied after fusion. Post-filtering an
> approximate-nearest-neighbour result set silently destroys recall, and you will not
> notice, because it fails by returning fewer good answers rather than by throwing.

---

## 04:00 — Live prototype

**[SCREEN]** Cut to Tab 2, the running UI. This is the longest segment and the only one
that must feel live. Type every query on camera.

Full detail for each beat — expected screen state, and the presenter-facing rationale —
is in **`13-demo-script.md`**. The narration below is the compressed video version.

### 04:00 — Query 1: reconstruction

**[SCREEN]** As Dev Sharma. Type: **"Why did we stop using Meridian Botanicals?"**
Trace strip animates. Decision card `dec_002` renders with the lineage rail. Scroll to the
alternatives, then expand the assumption panel — hold on the struck-through assumption.

**[NARRATION]**

> First question, as Dev — eight days in.
>
> Watch the trace. Eight nodes, each labelled deterministic or model. Node seven skipped
> itself: no contradiction candidates to assess. We don't spend a model call on work a
> `WHERE` clause does correctly.
>
> What comes back is not a document. It's a decision. Three alternatives with the reason
> each was rejected — and look at the second one: dual-sourcing wasn't wrong, it was
> rejected *at that volume*, with an explicit trigger to revisit above forty thousand units
> a month. That sentence is the difference between an archive and a decision system.
>
> And here is the part nobody writes down. The original decision rested on a stated
> assumption: twenty-one day quoted lead time, revisit above thirty. It reached forty-five.
> Twelve-day stockout. Serum launch pushed two months.
>
> The decision wasn't wrong when it was made — Meridian was twelve percent cheaper and the
> sample passed spec. The *assumption* failed. A team that can't tell those two things
> apart learns the wrong lesson from every reversal it has.

### 05:00 — Query 2: cross-brand precedent

**[SCREEN]** Still as Dev. Type: **"Has another Think9 brand launched multiple SKUs at
once? What happened?"** The generalized learning card renders with `SOURCE BRAND
REDACTED`. Scroll to the context-difference panel and hold on the verdict block.
Optionally cut to **[B-ROLL: `diagrams/cross-brand-learning.mmd`]** for 8 seconds over
the "boundary is enforced" line, then back to the UI.

**[NARRATION]**

> Second question — Dev's actual action item.
>
> He does not get Vanya's decision record; he isn't on that team. He gets a *generalized
> learning* — a de-identified pattern that a named human ratified into the portfolio tier.
> Source brand redacted. Brand A's confidential record never crosses to Brand B.
>
> Now the part I'd push hardest on if someone showed me this system: look at what it
> refuses to do. It does not say "they launched one SKU, so launch one SKU." It says this
> held under four conditions, two of them don't hold for Brewhaus, and one points the
> *opposite* way — quick-commerce rewards range depth, which is exactly Rohan's argument in
> that meeting.
>
> It surfaces what did *not* transfer: Vanya assumed sequencing SKUs would compound on the
> hero SKU's audience. It didn't. A system that only propagates successes drops that, and
> Brewhaus rediscovers it in October with real money.
>
> Evidence strength: low. n equals one, no counterfactual. We render that as a warning
> band, because a confident pattern with no sample size attached is a rumour with a
> database behind it.
>
> This is Szulanski's 1996 finding made operational. Two hundred and seventy-one
> best-practice transfers across eight companies: the barriers were not motivation. They
> were absorptive capacity, **causal ambiguity**, and arduous relationships. Capturing
> rationale attacks causal ambiguity directly — and naming two people to talk to attacks
> the third.

### 06:00 — Query 3: temporal validity

**[SCREEN]** Switch to Tab 3, **Kavya Iyer**. Make the persona switch visible — a
half-second on the header. Type: **"Is the Solstice SPF 50 pack claim still valid?"**
Trace strip: node 7 lights **amber**. Hold on the two-axis timeline for a full six seconds
without narration. Then the finding block. Then set the `as of` control to 19 Jan 2026 and
let the answer change on camera.

**[NARRATION]**

> Third question, and I'll be direct: I don't know of a document-search product that can
> answer this at all.
>
> January this year, Solstice locks pack copy — "Clinically proven SPF 50 protection."
> Kavya did the responsible thing. Looked up the Think9 claims standard. Found that
> ingredient-level evidence is acceptable. Checked the concentrations matched. Signed off.
> Every step of that is correct behaviour.
>
> She read the April 2024 standard. It was replaced in June 2025. She approved the copy
> **two hundred and three days** after the document she relied on stopped being true.
>
> *(pause)*
>
> Think about how search helps here. She searched. She *found* the document. **Finding it
> was the failure.** The document doesn't know it's been replaced, and a search index has
> no concept of "retrievable but no longer authoritative." Recency ranking doesn't save you
> either — version one isn't old and scruffy, it's a clean, confident, well-written legal
> standard that happens to be superseded.
>
> Under version two, an SPF number requires in-vivo testing on the finished formulation.
> There is no ingredient-level route. That pack went to print on the fifth of February.
>
> Notice what the system does *not* do. It does not tell you the claim is unlawful. It
> marks the decision disputed, states the conflict, cites both sides, and routes it to
> Legal by name. **Flag, never adjudicate.**
>
> It also finds the second-order failure: version two shipped with a transition obligation
> — re-review all the old pack copy before the next print run. That obligation is marked
> not fully executed. This isn't one bad meeting. It's a control that silently didn't run.
>
> *(set `as of`)* And this is the second time axis. I'm not asking "what's true now," I'm
> asking "what should we have known on the nineteenth of January." Same evidence, different
> answer — version two was already authoritative that morning. When somebody asks whether
> this was an honest mistake or a known rule ignored, this is the only kind of system that
> can answer without depending on whose memory you trust.

**[SCREEN]** Cut to **[B-ROLL: `diagrams/temporal-memory.mmd`]** for the closing 10 seconds
of the segment.

**[NARRATION]**

> Two independent axes. Valid time — when a decision governed the business. Transaction
> time — when Think9 believed it. We use Fowler's naming, *actual* and *record* time,
> because "valid and transaction" was found to confuse people who aren't database
> engineers.
>
> One honest note. PostgreSQL 18 gives us valid time natively — non-overlapping primary
> keys via `WITHOUT OVERLAPS`, so "no two authoritative decisions may overlap for the same
> scope" is a *database constraint*, not application logic. It gives us **nothing** for
> transaction time. Any proposal claiming Postgres does bitemporal out of the box is wrong.
> That axis is ours to build, and we build it explicitly.

---

## 07:00 — Human in the loop

**[SCREEN]** **[B-ROLL: `diagrams/human-in-loop.mmd`]** — full screen. At 07:30 cut to
Tab 5, the live ratification queue as Priya: a provisional extracted decision with
Approve / Edit / Reject and a required owner field.

**[NARRATION]**

> The control that decides whether this is trustworthy or merely impressive.
>
> The system acts autonomously only where actions are read-only and reversible: search,
> summarise, reconstruct, compare, and *detect* candidate contradictions. Everything that
> writes to authoritative memory stops at a human gate.
>
> Extraction produces a **provisional** record. It stays provisional until a named person
> ratifies it. Here's the queue: the proposed decision, its evidence, the extraction
> confidence, and an owner field that cannot be left blank. Approve, edit, or reject.
>
> Three things follow that aren't obvious.
>
> Rejected decisions **keep their rejection reason** — the ADR community's insight, and
> AWS's prescriptive guidance says it plainly: keeping the reason prevents future
> discussions on the same topic.
>
> Records are immutable. A revision writes a *new* record that supersedes the old one. We
> distinguish "supersedes," where the predecessor stops being authoritative, from "amends,"
> where it stays authoritative and is refined. A single boolean flag can't express that.
>
> And abstention is a first-class outcome. "I don't have enough evidence to answer this,
> here's who would know" is a correct and valuable response. In a system whose entire value
> proposition is trustworthiness, a confident fabrication is far more expensive than an
> honest refusal.
>
> This is also where I'll name our most likely failure mode, because you'll think of it
> anyway: if nobody ratifies, the memory goes stale and this becomes another document
> graveyard. The mitigation isn't a better model. It's accountable curation, a small
> number of named owners, and ratification embedded in rituals that already exist —
> launch retros, quarterly reviews — rather than a new destination people must remember to
> visit.

---

## 08:00 — Security

**[SCREEN]** **[B-ROLL: `diagrams/security.mmd`]**, then at 08:20 cut to the live two-window
comparison (Tab 2 Dev / Tab 4 Priya, same query), then at 08:40 to Window C — the terminal
— and run the pre-typed pytest command **on camera**.

**[NARRATION]**

> Permissions and injection are two orthogonal problems and I'll take them in order.
>
> Source ACLs are captured at ingestion, normalized to relation tuples at group grain,
> and — this is the part that matters — **projected onto every chunk row.** Chunking
> silently drops ACLs unless you do that explicitly; Microsoft documents it for Azure AI
> Search, and it's where most home-grown RAG leaks. If ACL ingestion fails, the content is
> **not indexed**. Fail closed.
>
> Same question, two identities. Dev is an associate brand manager; Priya sits in
> leadership. The margin-floor record is leadership-only. Dev gets an honest refusal and a
> route to a human. Priya gets the record.
>
> Look at Dev's trace: **zero candidates before ranking.** We didn't retrieve it and hide
> it. It never entered the candidate set, so it never entered a context window.
>
> But don't believe that because I clicked twice. *(run the tests)* Eight assertions.
> Permission leakage across the golden set must be zero and it's a hard gate — the build
> fails if one restricted record surfaces for the wrong identity.
>
> Now injection, honestly. Every document we ingest is attacker-authorable text. Slack AI
> was demonstrated leaking private-channel data through exactly this route in 2024, and
> Slack's response was that the retrieval scope was intended behaviour — so Think9 cannot
> outsource this risk to its source platforms.
>
> The clean frame is the lethal trifecta: private data access, untrusted content exposure,
> and external communication must not co-exist. We have the first two by construction. So
> our posture reduces largely to controlling the third — egress. The synthesis node has no
> tool access and no network egress. The UI does not auto-render outbound images or links,
> because that is the documented exfiltration channel and disabling it is the cheap,
> decisive control.
>
> And the honest position, which will be in the report in these words: **prompt injection
> is not solved.** Anthropic's own published containment work reports attack success rising
> from about 0.1 percent single-attempt to five or six percent under a hundred adaptive
> attempts, and says plainly that model-layer protection can never stand alone. We limit
> blast radius. We do not claim immunity. A vendor claiming ninety-five percent detection
> is telling you it fails one time in twenty — for a security control, that's a failing
> grade.
>
> Two more that belong to an India-based operator. Under the DPDP Act and the 2025 Rules,
> an over-permissioned AI index is squarely a security-safeguards problem, so PII detection
> at ingestion, documented retention and erasure paths, and data residency are design
> inputs, not afterthoughts. And a warning: semantic retrieval removes the obscurity that
> legacy over-permissioning was quietly relying on. Microsoft's own Copilot deployment
> blueprint opens with "remediate oversharing" as its first pillar. Think9 must budget a
> permission-hygiene phase **before** this goes live — which is why it's in week one of the
> plan.

---

## 09:00 — 30-day roadmap

**[SCREEN]** Full-screen four-week Gantt. Each week's bar fills as it's named, and each
carries its exit criterion in bold beneath it.

**[NARRATION]**

> Thirty days, four weeks, and each week has an exit criterion rather than a deliverable —
> because "we built the thing" is not evidence that the thing works.
>
> Week one: one brand, one domain, one source. Not thirty brands. Sourcing decisions on
> Vanya from Drive. Schema, bitemporal store, permission-aware retrieval — and the
> permission-hygiene audit runs here, first, before anything is indexed at scale.
> **Exit: zero permission leakage on the golden set. Hard gate.**
>
> Week two: extraction and ratification. The provisional-to-active pipeline and the queue.
> **Exit: measured extraction precision against a human-labelled golden set, plus at least
> twenty decisions ratified by real owners.** Not a demo — real records, real names.
>
> Week three: temporal and contradiction. Supersession chains, `as-of` queries,
> contradiction candidate detection. **Exit: temporal correctness on the golden set, and
> the system detects a seeded contradiction the team did not tell it about.**
>
> Week four: the second brand and cross-brand generalization — because the transfer
> boundary is the one thing you cannot validate with a single brand. **Exit: a ratified
> generalized learning retrieved by a user in the second brand, with a context-difference
> panel, and no leakage of the first brand's confidential record.**
>
> The sequencing principle: **narrow and deep, never broad and shallow.** The failure mode
> for a system like this is connecting thirty sources in week one, producing mediocre
> extraction across all of them, and destroying trust before anyone has a reason to
> ratify anything. Trust is the scarce resource here, and it is spent much faster than it
> is earned.

**[B-ROLL]** Optionally cut to `diagrams/deployment.mmd` for 6 seconds under the week-one
line.

---

## 10:00 — Business impact and close

**[SCREEN]** Full-screen: the measurement model as an equation with **named, unfilled
variables**. Every value slot is a visibly empty box. Then the closing card.

**[NARRATION]**

> I'm not going to show you an ROI number, and I want to be explicit about why.
>
> The statistics that usually fill this slide don't survive contact with their primary
> sources. "Knowledge workers spend two and a half hours a day searching" traces back
> through a broken citation chain to a 1998 conference paper that doesn't contain the
> claim. The famous ninety-five percent decision-effectiveness correlation is Bain saying
> ninety-five percent *confidence level* — a significance threshold, not a coefficient. If
> I put those on a slide and you know the sources, you're entitled to discount everything
> else I've said.
>
> So instead: a measurement model, with named variables Think9 populates from its own
> baseline.
>
> We adopt Bain's four dimensions as the KPI schema — decision **quality**, **speed**,
> **yield**, and **effort**. Effort is the most under-instrumented of the four and the
> easiest for this system to demonstrably reduce.
>
> The variables are: decisions per brand per month. Median time from question to
> sufficient context. Rework rate — decisions revisited because context was missing.
> Repeat-experiment rate across brands. Time-to-first-independent-decision for a new
> joiner. Precedent-reuse rate. And the counting rule: only decisions where the retrieved
> context demonstrably changed the choice or the timeline. Everything else is
> self-congratulation.
>
> Measure the baseline in week one, before anything is deployed. Otherwise there is no
> before.
>
> What the research does support is directional, and it's the answer to the obvious
> objection that speed trades against quality. McKinsey, twelve hundred and fifty-nine
> respondents: those reporting fast decision-making were **one point nine eight times more
> likely** to also report high quality. Bain: top-quintile decision performers show total
> shareholder returns roughly **six percentage points** higher. Eisenhardt found fast
> decision makers used *more* information and generated *more* alternatives, not fewer —
> speed comes from real-time information availability, not from cutting analysis short.
> One boundary condition we state rather than hide: Judge and Miller found decision speed
> associated with higher performance **only in high-velocity environments**. India's D2C
> consumer market qualifies. We say so rather than assume it.
>
> *(closing card)*
>
> One last piece of honesty. If Think9's problem were "we can't find things," the right
> answer is to buy Glean and stop, and I'd tell you that. Products already model decisions
> as objects — Cloverpop's Decision Bank and Aera's Decision Data Model both do, and
> engineering has had architecture decision records since 2011. Claiming novelty there
> would be false.
>
> The gap is narrower, and narrower is stronger. It's the **conjunction**: decisions
> *derived from artifacts people already produce* — because nobody is going to retroactively
> fill in a form for a decision that already happened in a Slack thread — carrying
> *bitemporal validity and supersession*, retrieved under *existing enterprise permissions*,
> and *generalized across sibling brands* — which strict per-user permission scoping
> structurally forbids.
>
> No product we could identify does all four. We say "we could not identify," not "does not
> exist," because a stealth product wouldn't surface.
>
> Buy the substrate — connectors, ACL sync, incremental crawling. That's the unglamorous
> seventy percent and there's no defensibility in it. Build the extraction and ratification
> pipeline, the bitemporal supersession layer, and the cross-brand transfer boundary.
> That's the twenty-five percent that is a hundred percent of the moat.
>
> Search returns documents. Decisions are not documents. Thank you.

---

## Post-production

| Step | Note |
|---|---|
| Trim | Cut every "um" and every pause over 1.5s. A tight 9:30 beats a loose 10:45. |
| Captions | Burn in or ship an SRT. Every number spoken must appear in text — reviewers verify figures by reading, not listening. |
| Lower thirds | On first appearance of each persona: name, role, and for Dev, *"joined 20 July 2026."* |
| Chapter markers | At each timestamp heading in this document. |
| Watermark | `SYNTHETIC DATA` persists for the full runtime. |
| Export | H.264 MP4, 1080p30, ~8–12 Mbps. Target under 300 MB. |
| Final check | Play it back at 50% size with sound off. If the on-screen text is unreadable, re-record at larger scale rather than fixing it in post. |

## Pre-publish verification

- [ ] Every statistic spoken is traceable to `research/sources.md`, with its label.
- [ ] No rejected claim from `sources.md` §0 appears anywhere: no "2.5 hours a day," no
      "95% correlation," no "$5.7M per 1,000 workers," no "8 months to productivity," no
      Dunbar's 150.
- [ ] Every Think9-specific number on screen is either from the synthetic seed data or a
      named empty variable. No invented Think9 facts or metrics.
- [ ] The 435-paths figure is spoken as **our arithmetic**, not as a citation.
- [ ] The ROI segment contains **no filled-in ROI number**.
- [ ] Build-vs-buy is stated plainly, and Cloverpop and Aera are named.
- [ ] The synthetic-data watermark is visible in every frame.
- [ ] **This notice at the top of this document is replaced with the actual video link —
      and only after the file exists.**
