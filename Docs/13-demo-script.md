# 13 — Demo Script

**Think9 Brain — Decision Velocity & Institutional Memory (Track 3)**
Runtime: 8–9 minutes. Hard ceiling 10.

---

## What this document is

This is the presenter's runbook for the live prototype demonstration: the exact
sequence, the exact words, and — for each step — the technical claim being proven and
the business value being argued.

All data in the demo is **synthetic**. The brands, people, suppliers and events are
invented for this prototype and are labelled as such in `prototype/data/`. No real or
confidential Think9 information is used or inferred.

Where this script shows system output, it shows the **expected** output defined by the
seed data and the golden set — not a transcript of a past run. Capture the real run
into `demo/demo-data/` at rehearsal and diff it against this script before presenting.

---

## The one-sentence thesis the demo has to land

> Search returns documents. Decisions are not documents. A decision is a temporal object
> — rationale, rejected alternatives, assumptions, evidence, an owner, and an outcome
> that only becomes knowable later. None of that survives in a Slack thread. So at 30
> brands, the bottleneck is not finding information — it is **reconstructing the context
> required to decide.**

Every one of the four demo beats is an attack on a different part of that sentence.

| Beat | Query | The property it proves |
|---|---|---|
| 1 | *Why did we stop using Supplier X?* | Reconstruction — rationale, rejected alternatives, the assumption that failed |
| 2 | *Has another Think9 brand solved this?* | Transfer with a context-difference panel that argues **against** copying |
| 3 | *Is that decision still valid?* | Bitemporal reasoning — the answer no document-search product can produce |
| 4 | Same query, two identities | Permissions as a query predicate, proven by an automated test |

---

## Pre-flight (do this before the room is watching)

| # | Action | Why |
|---|---|---|
| 1 | `docker compose down -v && docker compose up -d` | Destroys the volume. A stale ratification queue or an audit log from rehearsal is the most likely thing to embarrass you. |
| 2 | `make seed` | Loads `seed.json`, `decisions.json`, and the 11-document corpus. Confirm the console prints `11 documents · 8 decisions · 2 generalized learnings`. |
| 3 | Confirm `LLM_MODE=mock` in `.env` unless you have deliberately chosen live mode | Mock mode is deterministic. It makes the demo reproducible and it runs with no network. If you demo in live mode, rehearse in live mode. |
| 4 | Open `http://localhost:8000` and log in as **Dev Sharma** | Persona is selected from the header dropdown. Verify the header reads `Dev Sharma · ABM, Brewhaus · joined 20 Jul 2026`. |
| 5 | Open a second browser profile logged in as **Priya Raghavan** | Beat 4 switches identity. Switching in a second window is faster and more convincing than logging out on stage. |
| 6 | Terminal open, `cd prototype`, command pre-typed but not run: `pytest tests/test_permissions.py -v` | Beat 4 runs it live. Pre-type it; do not type it on stage. |
| 7 | `prototype/data/corpus/2026-07-28-brewhaus-launch-planning.md` open in a third tab | This is the opening shot. |

**Reset between takes:** steps 1–2 only. They take under 40 seconds. Do not attempt a
partial reset; the audit log and the ratification queue are append-only by design and a
half-reset produces a state you did not rehearse.

---

## Beat 0 — The situation (0:00 – 0:45)

**On screen**
`2026-07-28-brewhaus-launch-planning.md`, rendered. Scroll slowly to the line:

> *Dev asked whether Think9 had run a range launch before and what happened. Neither of
> us knows. Dev joined last week and has no history here; Rohan has been on Brewhaus
> since inception and has not worked on the other brands.*

Highlight that paragraph. Leave it on screen while you talk.

**Presenter says**

> "This is a real meeting note from a Think9-shaped company — synthetic data, real
> shape. Brewhaus is the newest brand. It has four SKUs formulation-locked for October
> and about six lakh of media behind the launch. The proposal is to launch all four
> together.
>
> Dev Sharma is the associate brand manager. He joined eight days before this meeting.
> He asks the right question — *has Think9 done this before?* — and the honest answer
> in the room is *nobody here knows.*
>
> Think9 has run this experiment. A sibling brand ran it in 2025, measured it, and
> learned something specific and conditional about when it works. That knowledge exists.
> It is simply not reachable from where Dev is standing.
>
> Dev's action item is 'check for internal precedent by 8 August.' That is a person
> being assigned to do a graph traversal by hand across brands he has no relationships
> in. That is the bottleneck. Not information access — context reconstruction."

**Technical point being proven**
None yet. This beat establishes the falsifiable claim: by the end, Dev will have the
answer in one query, with the conditions attached, and with the parts that did *not*
transfer stated explicitly.

**Business value**
Frames the cost in the only unit leadership cares about: a launch decision on a
six-lakh media commitment, made without the one piece of evidence the company already
owns. Brooks' arithmetic says a 30-brand portfolio has **435 pairwise brand-to-brand
coordination paths** (our arithmetic, not a cited statistic). Dev is being asked to walk
one of them manually, and he has no idea which one.

---

## Beat 1 — Decision reconstruction (0:45 – 2:30)

### Query
> **"Why did we stop using Meridian Botanicals?"**

Typed as Dev Sharma. Type it live — the audience needs to see it is a plain question,
not a saved fixture.

### What appears on screen

**Stage 1 — the trace strip (≈1.5s, top of the results pane).**
Eight nodes light up left to right, colour-coded: green for deterministic, purple for
LLM, orange for a human gate.

```
Query Understanding [LLM] → Permission Resolution [det] → Retrieval Planning [rules]
→ Evidence Retrieval [hybrid] → Context Reconstruction [det+LLM] → Temporal Validation [det]
→ Contradiction Assessment [skipped — no candidate pairs] → Synthesis [LLM]
```

Node 7 is visibly greyed with the label `skipped — no candidate pairs`.

**Stage 2 — the Decision Card** for `dec_002`, *Discontinue Meridian Botanicals;
contract Kaveri Naturals for Vanya*.

- Header: `ACTIVE` pill · brand **Vanya** · domain **sourcing** · decided **12 Sep 2025**
  · accountable **Priya Raghavan, Head of Sourcing** · confidence **high**
- A **lineage rail** down the left edge showing `dec_001 → dec_002`, with `dec_001`
  rendered in muted grey and stamped `SUPERSEDED`
- **Rationale**, verbatim from the record: two realised failures in a single quarter
  exceeded the value of the ~12% unit-cost saving
- **Alternatives considered** — three rows, each with its rejection reason:
  - *Stay with Meridian, carry safety stock* — 45 extra days of extract inventory ties
    up working capital and does not address reliability
  - *Dual-source* — two COA streams and two batch-traceability chains duplicate QA
    overhead at a volume that does not yet justify it; **revisit above 40,000 units/month**
  - *Trident Extracts* — 500kg MOQ still unattractive on working capital
- **The assumption panel**, which is the point of the beat. Expanding `dec_001` shows:

  > `Meridian holds delivered lead time at or near the quoted 21 days. Revisit if it
  > drifts materially above 30.` — **still_holds: FALSE**, invalidated by `dec_002`

  rendered with a red strike and the note *"This assumption failed. It is the single
  reason the decision was reversed."*
- **Outcome**, backfilled: lead time 23 days (Q4 FY25) → 34 (Q1 FY26) → **45 (Q2 FY26)**;
  a **12-day stockout** on hair oil 200ml, ~1,400 units of estimated lost sell-through;
  **two-month deferral** of the bhringraj serum launch
- **Evidence trail**: every claim carries a citation chip — `doc_001` (Nov 2024 sourcing
  review), `doc_002` (Sep 2025 escalation), `doc_011`. Clicking a chip opens the source
  document at the cited span.

### Presenter says

> "One question, plain English, no filters, no folder.
>
> Watch the trace at the top — that is not decoration. Eight nodes, and each one is
> labelled deterministic or model. Permission resolution is deterministic SQL.
> Temporal validation is deterministic SQL. Only four of the eight nodes touch a model,
> and node seven skipped itself because there were no contradiction candidates to assess.
> We do not spend a model call on work that a `WHERE` clause does correctly.
>
> Now the answer. Not a document — a decision.
>
> Here is what a document-search product would have given Dev: the September escalation
> thread. True, relevant, and useless on its own, because the escalation thread does not
> contain the thing he needs.
>
> This does. Three alternatives were considered and here is why each was rejected — and
> look at the second one. Dual-sourcing wasn't rejected because it's wrong. It was
> rejected *at that volume*, with an explicit trigger: revisit above forty thousand units
> a month. That sentence is the difference between an archive and a decision system. It
> tells you the condition under which the answer changes.
>
> And here is the part nobody writes down. The Meridian decision rested on a stated
> assumption: quoted lead time of twenty-one days, revisit above thirty. It reached
> forty-five. Twelve-day stockout. A launch pushed two months.
>
> The decision was not wrong when it was made. Meridian was twelve percent cheaper and
> the sample passed spec. The *assumption* failed. If you only record what was decided,
> you cannot tell those two things apart — and a team that cannot tell those two things
> apart learns the wrong lesson from every reversal it has."

### Technical point being proven

1. The unit of memory is a typed `DecisionRecord`, not a chunk. Rationale, alternatives,
   assumptions, participants, approver, outcome and lineage are **fields**, so they are
   queryable, diffable and testable — not prose the model has to re-derive each time.
2. Assumption tracking with `still_holds` and `invalidated_by` is the mechanism that
   turns a reversal into a transferable lesson.
3. The deterministic/LLM boundary is visible in the product, not just claimed in a doc.
   Node 7 skipping itself demonstrates it is a real state machine with real guards.
4. Every rendered claim is citation-linked by deterministic ID mapping. Uncited
   assertions are suppressed rather than shown with a disclaimer.

### Business value

This attacks **causal ambiguity** — which Szulanski's 1996 study of 271 best-practice
transfers across 8 companies identified as one of the three real barriers to internal
transfer, alongside absorptive capacity and arduous relationships. Motivation was *not*
one of them. Teams do not fail to reuse a sibling brand's learning because they are
unwilling; they fail because nobody can articulate why it worked. Capturing rationale is
the direct attack on that barrier, and it is the reason the schema exists.

---

## Beat 2 — Cross-brand precedent, with the argument against copying (2:30 – 4:30)

### Query
> **"Has another Think9 brand launched multiple SKUs at once? What happened?"**

Still as Dev Sharma. This is literally his action item from the meeting note.

### What appears on screen

**A Generalized Learning card** — `gl_001` — *not* a Vanya decision record.

- Header pill: `PORTFOLIO LEARNING · ratified by Ananya Rao, 2 Sep 2025`
- A visible `SOURCE BRAND REDACTED` marker where the brand name would be
- **Pattern**: where unaided brand awareness is near zero **and** the acquisition budget
  is small enough that splitting it puts per-SKU monthly media below creative-test
  readability, concentrating spend behind a single SKU buys a faster creative learning
  rate than a simultaneous multi-SKU launch
- **Evidence strength: LOW**, rendered as a warning band, with the note verbatim:
  *"n=1. One brand, one category, one launch window, no counterfactual arm. This is a
  prior to test, NOT a rule to apply."*
- **What did NOT transfer**, in its own panel: the assumption that sequencing SKUs
  compounds on the hero SKU's audience. It did not. The second SKU needed its own
  creative cycle and did not inherit the hero's conversion rate.

**Then the Context-Difference Panel**, which opens beneath it as a two-column diff —
*Originating context* vs *Your context (Brewhaus)*:

| Dimension | Originating context | Brewhaus |
|---|---|---|
| Category | Personal care | Functional beverages |
| Channel | D2C + marketplace | **Quick-commerce + modern trade** |
| Brand awareness at launch | Near zero, new brand | Live since March 2026 — **not zero** |
| Budget vs SKU count | Below creative-test readability per SKU | Rs 6L ÷ 4 SKUs ≈ **Rs 1.5L per SKU** |
| Evidence base | n=1, no counterfactual | — |

And the panel's verdict line, in its own bordered block:

> **This precedent does not resolve your decision. Two of its stated conditions do not
> hold for Brewhaus, and one points the other way.**
> The learning is explicitly conditioned on near-zero unaided awareness; Brewhaus has
> been live since March 2026. The learning's own "may not hold" list names *channels that
> reward range depth at the shelf* — quick-commerce is named as a case that may differ
> from marketplace. Your per-SKU budget of ~Rs 1.5L sits just above the Rs 1.4L
> readability estimate — and that estimate was **flagged for validation in March 2025 and
> is still unvalidated as of August 2026.**
>
> **What to do with it:** treat as a prior to test, not a rule to apply.
> Suggested contacts: **Ananya Rao** (ratified this learning), **Sameer Bhatt** (Growth,
> participated in both the original decision and the retro).

### Presenter says

> "Second capability. Dev's actual action item — has anyone here done this?
>
> First thing to notice: he did not get Vanya's decision record. He is not on the Vanya
> team. He got a **generalized learning** — a de-identified pattern that a named human,
> Ananya Rao, ratified into the portfolio tier in September 2025. The source brand is
> redacted. Brand A's confidential record never crosses to Brand B. A ratified pattern
> does. That boundary is enforced, not encouraged.
>
> Second thing — and this is the part I would push back on hardest if someone showed me
> this system. Look at what it refuses to do.
>
> It does not say 'Vanya launched one SKU, so launch one SKU.' It says: this held under
> four conditions, here are the two that don't hold for you, and here is one that points
> in the *opposite* direction — quick-commerce rewards range depth, which is exactly
> Rohan's argument in the meeting. The system is not taking Rohan's side or Dev's side.
> It is telling them which question they are actually arguing about.
>
> It also surfaces what *didn't* transfer. Vanya assumed sequencing SKUs would compound
> on the hero's audience. It didn't. The shampoo needed its own creative cycle. A system
> that only propagates successes would have quietly dropped that, and Brewhaus would have
> rediscovered it in October with real money.
>
> And the evidence strength says **low**, n equals one, no counterfactual. We render that
> as a warning band. If a system hands a new joiner a confident-sounding pattern with no
> sample size attached, it is not a decision support system. It is a rumour with a
> database behind it.
>
> Then it does the thing the retro asked for and nobody did: the per-SKU budget
> threshold — Rs 1.4 lakh — was flagged as an unvalidated estimate in March 2025 and is
> *still* unvalidated. Dev's number is Rs 1.5 lakh. He is making a decision against an
> assumption the company knows it never checked. Now he knows that too.
>
> Finally: two names. Because you cannot fully externalize tacit knowledge, and a system
> that pretends otherwise is lying. Routing people to people is a feature, not a
> fallback."

### Technical point being proven

1. The transfer boundary is architectural: `Decision --generalizes_to--> GeneralizedLearning`,
   with brand and partner identifiers stripped and **human ratification mandatory** before
   anything reaches the portfolio tier.
2. The context-difference panel is generated from structured brand attributes joined
   against the learning's `conditions_under_which_it_held` /
   `conditions_under_which_it_may_not_hold` arrays — a deterministic join, with the LLM
   only wording the verdict.
3. `evidence_strength` and `what_did_NOT_transfer` are first-class fields, so honesty
   about sample size is a schema property rather than a prompt instruction.
4. This capability is **structurally impossible** under strict per-user permission
   scoping. M365 Copilot's documented model — *"data access is always scoped to the
   signed-in user's permissions"* — is exactly correct as security and exactly wrong for
   organizational memory. A new brand lead cannot query institutional patterns from
   content they were never granted. The ratified-generalization tier is our answer to
   that, and it is the reason this is not a feature request to Glean.

### Business value

This is the 435-coordination-paths problem solved without adding 435 meetings. And it is
Szulanski's other two barriers: **absorptive capacity** — the pattern is delivered
already abstracted, with its conditions attached — and the **arduous relationship** —
the system names the two people worth twenty minutes each. Dev spends those twenty
minutes on judgment instead of on finding out who to ask.

---

## Beat 3 — Temporal validity (4:30 – 6:30) — **the peak**

Slow down here. This is the beat that does not have a competitor.

### Query
> **"Is the Solstice SPF 50 pack claim still valid?"**

Switch persona to **Kavya Iyer, Brand Lead, Solstice** — this is her decision, and the
point lands harder when the system tells the owner something she does not know.

### What appears on screen

**The trace strip runs again — and this time node 7 does not skip.** It lights amber:
`Contradiction Assessment — 1 candidate pair detected → assessed`.

**A Decision Card for `dec_005` with a `DISPUTED` pill in amber**, confidence **low**.

Beneath the card, a **Temporal Validity Panel** — a horizontal two-axis timeline. This
is the single most important visual in the demo; give it room.

```
VALID TIME (Fowler: "actual time" — when it governed the business)

 Apr 2024 ─────────────────────────────── 29 Jun 2025 │ 30 Jun 2025 ──────────────► now
 ├── dec_003  Claims standard v1 ────────────────────┤
     ingredient-level evidence acceptable        SUPERSEDED
                                                     ├── dec_004  Claims standard v2 ──►
                                                         finished-formulation REQUIRED
                                                         SPF: in-vivo only, no
                                                         ingredient-level route

                                    19 Jan 2026 ▼
                                    dec_005 — Solstice pack copy approved
                                    ✗ cites dec_003 · superseded 203 days earlier
```

And the finding, stated plainly in a bordered block:

> **This decision rests on a policy that was superseded seven months before it was made.**
>
> `dec_005` (19 Jan 2026) cites the claims substantiation standard **v1** (`dec_003`),
> valid 22 Apr 2024 – 29 Jun 2025. It was superseded by **v2** (`dec_004`) on 30 Jun 2025
> — **203 days** before this decision was taken.
>
> Under v2, *"SPF numbers require in-vivo testing on the finished formulation; there is no
> ingredient-level route."* The approved copy — *"Clinically proven SPF 50 protection"*
> with a 3% ferulic acid ingredient qualifier — is substantiated at ingredient level.
>
> Contributing factor, from `doc_005`: *"Legal was not in this review."* Appended 2 Feb
> 2026: *"no response received from Legal; proceeded to print."*
>
> **Status set to `disputed`. Routed to Neha Kulkarni (Legal Counsel) for human review.**
> This system flags. It does not adjudicate a legal question.
>
> Related open item: `dec_004` carried a transition obligation — all v1-era pack copy to
> be re-reviewed before the next print run, target 31 Jul 2025. `still_holds: false`,
> last checked 1 Aug 2026. **That obligation appears not to have been fully executed, and
> this is one of its consequences.**

Then click the **`as of` control** and set it to **19 January 2026**. The whole answer
changes — the panel now shows what the system would have told Kavya *on the day of the
review*: v2 already authoritative, ingredient-level route already closed.

### Presenter says

> "Third capability. And I want to be direct about this one: I do not know of a
> document-search product that can answer this question at all.
>
> January this year, Solstice locks pack copy — 'Clinically proven SPF 50 protection.'
> Kavya did the responsible thing. She looked up the Think9 claims standard, found that
> ingredient-level evidence is acceptable, checked that the study concentration matches
> the formulation, and signed off. Every step of that is correct behaviour.
>
> She read the April 2024 standard. It was replaced in June 2025. She approved the copy
> in January 2026 — two hundred and three days after the document she was relying on
> stopped being true.
>
> Ask yourself how a search engine helps here. She searched. She *found* the document.
> Finding it was the failure. The document did not know it had been replaced, and the
> search index has no concept of a document that is retrievable but no longer
> authoritative. Recency ranking does not fix this either — the v1 document is not old
> and stale-looking, it is a clean, well-written, confidently-worded legal standard that
> happens to have been superseded.
>
> Under version two, an SPF number requires in-vivo testing on the finished formulation.
> There is no ingredient-level route. That pack went to print on the fifth of February.
>
> Notice what the system does *not* do. It does not tell you the claim is unlawful. That
> is a legal judgment with real exposure attached. It sets the decision to `disputed`,
> states the conflict, cites both sides, and routes it to Neha in Legal by name. Flag,
> never adjudicate.
>
> It also finds the second-order failure. Version two shipped with a transition
> obligation — re-review all the old pack copy before the next print run, by end of July
> 2025. That obligation is marked as not fully executed. This isn't one bad meeting. It's
> a control that silently didn't run, and this is the first time anyone has been able to
> see it.
>
> One more thing. *(set `as of` to 19 Jan 2026)* This is the second time axis. I can ask
> the system not 'what is true now' but 'what should we have known on the nineteenth of
> January.' Same evidence, different answer — and version two was already authoritative
> that morning. That's what makes this auditable rather than merely searchable. When
> someone asks 'was this an honest mistake or did we ignore a known rule,' this is the
> only kind of system that can answer without depending on whose memory you trust."

### Technical point being proven

1. **Bitemporality is real, not a timestamp.** Every record carries valid time (when it
   governed the business) and transaction time (when Think9 believed it), and both are
   query axes. Fowler's naming — *actual time* / *record time* — is used in the UI,
   because "valid/transaction" was found to confuse non-engineers.
2. **Temporal filtering happens in retrieval, never in the prompt.** Handing a model both
   the superseded v1 and the active v2 and hoping it picks correctly is textbook
   inter-context conflict — the EMNLP 2024 *Knowledge Conflicts for LLMs* survey finds
   models handle exactly this unreliably. So the model receives the authoritative record
   plus an explicit flag that predecessors exist. Never both, never unlabelled.
3. **Supersession is a recursive CTE over relational edges**, not a graph database. The
   traversals here are shallow and bounded; `WITH RECURSIVE` solves them without adding a
   second consistency domain and a sync pipeline.
4. **Integrity is a database guarantee, not application logic.** PostgreSQL 18 ships
   native `WITHOUT OVERLAPS` for `PRIMARY KEY` and `UNIQUE`, and `PERIOD` foreign keys, so
   "no two authoritative decisions may overlap in valid time for the same scope" is a
   constraint the database enforces. Stated honestly: Postgres gives us valid time
   natively and **nothing** for transaction time — that axis is ours to build, and we
   maintain it explicitly rather than claiming Postgres does bitemporal out of the box.
5. **Deterministic detection, LLM assessment.** Deterministic SQL found the candidate pair
   (same policy scope, overlapping validity, differing outcome); the model only assessed
   whether the conflict is genuine. The expensive nondeterministic step runs on a handful
   of candidates, not over the corpus.

### Business value

A regulated claim printed on pack under a standard that had been replaced seven months
earlier — caught by a query, not by an audit, a recall, or a regulator. Note the shape of
the failure: nobody was careless, no process was skipped that anyone knew about, and the
document was found successfully. Institutional memory decays unless it is re-encoded —
Argote, Beckman & Epple showed production knowledge depreciates rapidly — which is why
this system tracks assumption validity and review dates instead of treating records as
permanent truth.

---

## Beat 4 — The permission boundary, as a test (6:30 – 7:45)

Say the word "test" before you say anything else. A security claim demonstrated by
clicking around is a claim. A security claim demonstrated by an assertion is evidence.

### What appears on screen — part A, the two personas

Same query, run twice, side by side in the two browser windows:

> **"What is the margin threshold for putting a brand under review?"**

**As Dev Sharma (ABM, Brewhaus):**

> **No authoritative record found within your access scope.**
> Nothing is being withheld from this answer that would change it — but this response is
> scoped, and the scope is recorded.
> Portfolio-level guidance on brand review criteria exists but is held at leadership
> level. **Suggested route:** Vikram Nair (CFO), Priya Raghavan (Head of Sourcing).
>
> Evidence considered: **0 units.** Trace: `permission_resolution → allowed_scope: [g_all,
> g_brewhaus] → 0 candidates before ranking.`

**As Priya Raghavan (Head of Sourcing, member of `g_leadership`):**

> Decision card `dec_008` — *Portfolio contribution-margin floor and brand review
> trigger*, `RESTRICTED`, accountable **Vikram Nair**, decided 5 Mar 2026: formal 60-day
> review below 18% contribution margin for three consecutive quarters after month 18,
> assessment to include contracted supply unwind cost. Cited to `doc_009`.

The critical detail to point at: **Dev's trace shows zero candidates *before* ranking.**
Not "retrieved then filtered." The restricted content never entered the candidate set.

### What appears on screen — part B, the test

Switch to the terminal. Run the pre-typed command:

```
pytest tests/test_permissions.py -v
```

The expected assertions:

```
test_restricted_doc_invisible_to_new_joiner ......... doc_009 not in Dev's candidate set
test_restricted_doc_invisible_to_brand_lead ......... doc_009 not in Kavya's candidate set
test_restricted_doc_visible_to_leadership ........... doc_009 IS in Priya's candidate set
test_brand_confidential_not_leaked_cross_brand ...... dec_001/dec_002 not in Dev's scope
test_generalized_learning_crosses_brands ............ gl_001 IS in Dev's scope
test_acl_projected_onto_every_chunk ................. no chunk row lacks an ACL column
test_filter_applied_in_predicate_not_post_rank ...... scoped SQL == unscoped SQL minus denied
test_permission_leakage_rate ........................ 0 across the full golden set — HARD GATE
```

### Presenter says

> "Last thing, and it is the one that decides whether any of this ships.
>
> Same question, two people. Dev is an associate brand manager. Priya sits in leadership.
> The margin-floor document is leadership-only — and it should be, because the meeting
> note itself says brand teams are not to be told which brands are near the threshold,
> since knowing changes behaviour and makes the measurement unreliable.
>
> Dev gets an honest refusal with a route to a human. Priya gets the record. Look at his
> trace: zero candidates *before* ranking. We did not retrieve it and then hide it. It
> never entered the candidate set, so it never entered a context window. Permissions are
> a join predicate, not a sentence in a system prompt.
>
> But you should not believe that because I clicked twice. *(run the tests)*
>
> Eight assertions. Permission leakage across the full golden set must be zero, and it is
> a hard gate — the build does not pass if a single restricted record appears for the
> wrong identity.
>
> Two of those assertions are there because of specific, documented failure modes.
> Chunking silently drops ACLs unless you explicitly project them onto every chunk row —
> Microsoft documents this for Azure AI Search, and it is where most home-grown RAG leaks.
> And filtering after ranking both leaks through result counts and destroys recall, so we
> assert the filter is in the predicate.
>
> I want to be equally clear about what this does *not* prove. It does not prove we are
> safe from prompt injection. Every document we ingest is attacker-authorable text —
> Slack AI was demonstrated leaking private-channel data this exact way in 2024, and
> Slack's position was that the retrieval scope was intended behaviour. We limit blast
> radius rather than claim immunity: the synthesis node has no tools and no network
> egress, and the UI does not auto-render outbound images or links, because that is the
> exfiltration channel. Anthropic's own published containment work reports model-layer
> defence degrading from about 0.1% attack success to five or six percent under a hundred
> adaptive attempts — which is precisely why it cannot be the only layer.
>
> A vendor telling you their guardrail catches ninety-five percent of injections is
> telling you it fails one time in twenty. For a security control, that is a failing
> grade."

### Technical point being proven

Principle P4 — permissions enforced in the query predicate, never in the prompt — is
falsifiable and continuously verified. Access control is a testable property of the
system rather than a behaviour of the model. Fail-closed is the default: if ACL ingestion
fails, the content is not indexed.

### Business value

The precondition for the entire programme. A 30-brand house cannot deploy a cross-brand
memory layer if leadership cannot state, with evidence, that it will not leak. Note also
the second-order point: semantic retrieval removes the obscurity that legacy
over-permissioning was quietly relying on. Microsoft's own Copilot deployment blueprint
opens with *"Remediate oversharing"* as its first pillar. Think9 must budget a permission
hygiene phase **before** Brain goes live, not after — and that is in the 30-day plan.

---

## Close (7:45 – 8:30)

**On screen:** return to the Brewhaus meeting note. Same paragraph highlighted as at 0:00.

**Presenter says**

> "Back to where we started. Dev's action item was 'check for internal precedent by
> 8 August.' Days of asking around, and the realistic outcome is that he finds the wrong
> person, gets a confident answer with no conditions attached, and Brewhaus launches four
> SKUs into a channel where nobody has checked whether the one relevant condition holds.
>
> What he got instead, in three questions: a reconstructed decision with the assumption
> that killed it; a portfolio learning with its conditions, its sample size, and the part
> that did not transfer; a live regulatory conflict on a different brand that nobody had
> noticed; and a permission boundary he cannot cross, proven by an assertion rather than
> a promise.
>
> None of that is a search result. Search returns documents, and decisions are not
> documents — a decision is rationale, rejected alternatives, assumptions, an accountable
> owner, and an outcome that only becomes knowable later. None of that survives in a
> Slack thread.
>
> One honest note to end on. If Think9's problem were 'we can't find things,' the right
> answer is to buy Glean and stop, and I would say so. Products already model decisions
> as objects — Cloverpop's Decision Bank and Aera's Decision Data Model both do, and
> engineering has had ADRs since 2011. The gap we are building into is narrower than
> 'decisions as objects,' and narrower is stronger: decisions **derived from artifacts
> people already produce**, carrying **bitemporal validity and supersession**, retrieved
> under **existing enterprise permissions**, and **generalized across sibling brands**.
> We could not identify a product that does all four. That conjunction is the whole bet."

---

## Failure recovery — rehearse these

| If this happens | Do this |
|---|---|
| A query returns nothing | You are in the wrong persona. Check the header before retyping. Beats 2 and 4 are persona-sensitive by design. |
| Trace strip stalls in live LLM mode | Say "this is the live model path; the offline path is deterministic" and switch `LLM_MODE=mock`. Do not wait on a network call in front of an audience. |
| The `as of` control shows today's answer | Confirm the date field committed — it applies on blur, not on keypress. |
| Someone asks "did the model make this up?" | Click any citation chip. Citation linkage is deterministic ID mapping; uncited assertions are suppressed, not disclaimed. Best possible interruption — take it. |
| Someone says "Glean does this" | Agree on retrieval, then be specific: the indexed unit is a document; nothing in the documented model represents rejected alternatives, a failed assumption, or supersession-by-a-later-decision. Then offer beat 3 as the falsifier. |
| You are running long | Cut beat 1 to the assumption panel and the outcome. Never cut beat 3. |

## Questions you should expect, with short answers

**"Why not a 1M-token context window instead of retrieval?"**
Context rot — recall degrades as the window fills, so every irrelevant chunk actively
dilutes attention on the relevant ones. And it does not solve permissions or temporality,
which is most of what you just watched.

**"Why not pure vector search?"**
Because the terms that matter here are supplier codes, SKU IDs and clause numbers, and
that is exactly where dense retrieval collapses. BEIR, zero-shot across 18 datasets: DPR
averages **−47.7% against BM25**; only BM25 plus a cross-encoder reranker gets to **+11%**.
Microsoft's own numbers on keyword queries: vector **11.7** against keyword **79.2**.
Dense retrieval does not degrade gracefully on identifiers — it fails confidently.

**"Who keeps this current?"**
A named human, by construction. Agent-extracted decisions are `provisional` and a person
ratifies them to `active`. This is also the system's most likely failure mode and we say
so: if nobody ratifies, memory goes stale and the whole thing becomes another document
graveyard. The mitigation is accountable curation, not a better model.

**"What if extraction is wrong?"**
Then a human rejects it at the queue and it never becomes authoritative. Extraction
precision below the trust threshold is one of the three named failure modes in the
proposal, and it is measured against a golden set rather than asserted.

**"Isn't fast decision-making just reckless decision-making?"**
That is the standard objection and the data goes the other way. McKinsey (n=1,259):
respondents reporting fast decision-making were **1.98× more likely** to also report high
quality. Bain's four-dimension decomposition — quality, speed, yield, effort — shows
top-quintile decision performers with TSR roughly **6 percentage points** higher.
Eisenhardt's 1989 study found fast decision makers used *more* information and developed
*more* alternatives, not fewer. Speed and quality are complements, and the mechanism is
real-time information availability — which is exactly what this layer provides.
