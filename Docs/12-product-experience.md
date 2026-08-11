# 12 — Product Experience

> The interface is not a wrapper around the model. It is the control surface that decides
> what a person is allowed to believe on the strength of a machine-assembled answer.

---

## 1. The framing decision: an intelligence surface, not a chat product

Almost every enterprise AI product built since 2023 has defaulted to a chat window. For
Think9 Brain that default is wrong, and the reason is not aesthetic.

A chat transcript makes **the model** the visible authority. Text arrives, fluent and
undifferentiated, and the human is asked to trust the speaker. Think9 Brain's entire thesis
is the opposite: **the ratified record is the authority, and the model is a renderer.** The
interface has to make that legible in the first second, or the product inherits exactly the
trust problem it exists to solve.

| Chat product | Think9 Brain |
|---|---|
| Answer is prose; structure is implied | Answer is a **typed object** with named, always-present fields |
| Confidence is conveyed by tone | Confidence is a **stated field** with a stated basis |
| Missing information reads as an absence of prose | Missing information is a **rendered empty field** — "no outcome recorded yet" |
| Sources are footnotes | Evidence is a first-class panel; **uncited claims never render** |
| Conversation is the unit | The **decision** is the unit; conversation is one entry point among several |
| Freshness is implicit | Every record carries **validity in time** and its position in a supersession chain |

There is still a text input. Natural language is the right way to *ask*. It is the wrong way
to *answer*, when the answer has nine mandatory parts and a legal exposure attached to two of
them.

**One consequence worth stating up front:** every mockup below is reachable without a
conversation. Deep links to a decision, a lineage chain, or a contradiction are permanent,
shareable (permission-checked on every load), and citable in a meeting. A product whose
knowledge only exists inside someone's chat history has not externalized anything.

---

## 2. The eight surfaces

The narrative running through the mockups is the one from the seeded corpus: **Dev Sharma,
an Associate Brand Manager on Brewhaus who joined on 20 July 2026, has been asked to find out
whether Think9 has ever run a range launch before, by 8 August.** Today is 10 August 2026.
Currently his only route to that answer is somebody's memory.

### 2.1 Search entry — with brand and as-of scoping made explicit

Scope is not an advanced setting hidden behind a gear icon. It is on the primary surface,
because *"as of when"* and *"whose brand"* change the answer, and a user who does not know
the scope cannot evaluate the answer.

```
┌──────────────────────────────────────────────────────────────────────────┐
│  Think9 Brain                              Dev Sharma · ABM · Brewhaus   │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│   Ask the organization                                                   │
│  ┌────────────────────────────────────────────────────────────────────┐  │
│  │ Have we launched a multi-SKU range before, and what happened?    ⏎ │  │
│  └────────────────────────────────────────────────────────────────────┘  │
│                                                                          │
│  SCOPE                                                                   │
│   Brands   [ All brands I can access  ▾ ]   3 of 30 · why? ⓘ             │
│   As of    ( • ) Today — 10 Aug 2026                                     │
│            (   ) A date in the past  [ dd/mm/yyyy ]                      │
│            [ ] Also show what we BELIEVED then, not what we know now     │
│   Domain   [ Any ▾ ]  sourcing · legal · marketing · ops · org           │
│                                                                          │
│  ─────────────────────────────────────────────────────────────────────   │
│  Answers are drawn only from records you already have access to.         │
│  Coverage: sourcing, legal, marketing · Mar 2024 → Aug 2026   [details]  │
└──────────────────────────────────────────────────────────────────────────┘
```

Four deliberate choices:

| Element | Why it is there |
|---|---|
| `3 of 30 · why?` | The user is told the *size* of their own scope, never the size of what is hidden. See §2.8 — this counts brands the user is entitled to, which is not a leak. |
| Two separate time axes | Valid time and transaction time answer genuinely different questions (`02 §6.2`). Conflating them into one "date filter" would silently answer the wrong one. |
| The belief checkbox is **off** by default | The common question is "what was true then." "What did we believe then" is an audit and post-mortem question, and surfacing it by default would confuse the 95% case. |
| Coverage line | Sets the honest expectation before the query, not after a disappointing result. See §5. |

### 2.2 The Decision Card

This is the product. Everything else is navigation to and from it.

```
┌──────────────────────────────────────────────────────────────────────────┐
│  ← Have we launched a multi-SKU range before, and what happened?         │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  dec_006 · Vanya · marketing                                             │
│                                                                          │
│  DECISION                     [ACTIVE]  [CONFIDENCE: MEDIUM · why? ⓘ]    │
│  Launch hair oil 200ml as a single hero SKU with 100% of acquisition     │
│  spend behind it for eight weeks, then add SKUs at intervals — rather    │
│  than launching all five production-ready formulations at once.          │
│  Decided 11 Mar 2025 · governs from 1 Apr 2025 · no end date  [doc_006]  │
│                                                                          │
│  WHY                                                                     │
│  Unaided brand awareness was near zero, so a five-SKU product page       │
│  asks a first-time buyer to choose before having any reason to trust     │
│  the brand. Splitting the budget five ways would put per-SKU media       │
│  below the level at which a creative test can be read with               │
│  confidence.                                                  [doc_006]  │
│                                                                          │
│  ALTERNATIVES CONSIDERED                                                 │
│  ✗ Simultaneous five-SKU portfolio launch                                │
│    Rejected: budget fragmentation would produce five underpowered        │
│    experiments rather than one adequately powered one. Range-            │
│    signalling judged less valuable than trust-building at zero           │
│    awareness.                                                 [doc_006]  │
│                                                                          │
│  ASSUMPTIONS IT RESTED ON                              3 recorded        │
│  ✓ HOLDS          Unaided awareness near zero, so trust-building         │
│                   beats range-signalling.                     [doc_006]  │
│  ⚠ FAILED         Sequencing SKUs compounds on the hero SKU's            │
│                   audience.                                              │
│                   Invalidated by dec_007 — shampoo at week 8 did not     │
│                   inherit the hero SKU's conversion rate.     [doc_007]  │
│  ? NEVER VALIDATED  Rs 1.4L per SKU per month is below creative-test     │
│                   readability. Recorded as an ESTIMATE on 11 Mar 2025,   │
│                   flagged for validation, still unvalidated 17 months    │
│                   later. Load-bearing for the WHY above.      [doc_006]  │
│                                                                          │
│  OUTCOME                                    recorded 26 Aug 2025         │
│  Contribution-margin payback reached in week 11. Creative readability    │
│  reached in ~9 days per test. The sequencing assumption failed, and      │
│  deferred revenue cost more in working-capital terms than modelled.      │
│  ⚠ No counterfactual exists — this is one measured arm, not a            │
│    controlled comparison.                                     [doc_007]  │
│                                                                          │
│  LINEAGE                                                                 │
│  Supersedes     — nothing. First recorded decision on this question.     │
│  Superseded by  — nothing. Authoritative as of 10 Aug 2026.              │
│  Generalizes to → gl_001  (ratified · evidence strength LOW · n=1)       │
│                                                                          │
│  PEOPLE                                                                  │
│  Arjun Mehta (approver, Brand Lead — Vanya) · Sameer Bhatt (Growth) ·    │
│  Ananya Rao (Consumer Insights)                            [message]     │
│                                                                          │
│  EVIDENCE                                                                │
│  2 documents · 5 cited passages · 0 uncited claims in this card          │
│  doc_006  Vanya launch strategy, meeting notes, 11 Mar 2025              │
│  doc_007  Vanya launch retro, experiment report, 26 Aug 2025             │
│                                                    [view cited passages] │
│                                                                          │
│  ─────────────────────────────────────────────────────────────────────   │
│  [ ▸ Would we decide this the same way today? ]                          │
└──────────────────────────────────────────────────────────────────────────┘
```

Expanding the last control does **not** produce a yes or a no. The system has no basis for
one, and a confident verdict here would be the exact automation bias the design is built to
resist. It produces a checklist of what has moved since:

```
┌──────────────────────────────────────────────────────────────────────────┐
│  WOULD WE DECIDE THIS THE SAME WAY TODAY?                                │
│                                                                          │
│  The system does not answer this. It shows you what has changed since    │
│  11 Mar 2025 and leaves the judgement where it belongs.                  │
│                                                                          │
│  ⚠ 1 of 3 assumptions FAILED                                             │
│    "Sequencing SKUs compounds on the hero SKU's audience" — invalidated  │
│    by the retro. The staged-rollout half of this decision does not have  │
│    the support it was given.                                             │
│                                                                          │
│  ? 1 of 3 assumptions was NEVER VALIDATED                                │
│    The Rs 1.4L readability floor is an estimate that the WHY depends on. │
│    17 months on, nobody has tested it. This is the weakest joint in the  │
│    reasoning.                                                            │
│                                                                          │
│  ✓ The core rationale still stands on its own terms                      │
│    Payback in week 11 and ~9-day creative readability were both          │
│    achieved and recorded.                                     [doc_007]  │
│                                                                          │
│  ○ No policy this decision relies on has been superseded.                │
│  ○ No later decision contradicts it.                                     │
│                                                                          │
│  → Owner for a re-review: Arjun Mehta (approver)          [ask Arjun]    │
└──────────────────────────────────────────────────────────────────────────┘
```

Note the `?` glyph carrying its own status. **Never-validated is not a weaker "holds"** — it
is a third state, and collapsing it into a binary would hide the single most useful thing on
this card. The seeded record models it as `still_holds: null` for exactly that reason.

### 2.3 Lineage — the supersession chain, on two time axes

The clearest case in the corpus is the supplier reversal. This view exists because a list of
two decisions sorted by date does not communicate *replacement*; it communicates *sequence*,
which is a different and much weaker claim.

```
┌──────────────────────────────────────────────────────────────────────────┐
│  LINEAGE · Vanya · primary extract supplier                              │
│  Viewing: valid time (when it governed the business)      [switch axis]  │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│   valid time ────────────────────────────────────────────────────────►   │
│   15 Nov 2024                   30 Sep │ 1 Oct 2025         10 Aug 2026  │
│                                                                          │
│   ███████████████████████████████████████                                │
│   dec_001 · Meridian Botanicals · [SUPERSEDED]                           │
│   contracted on unit cost — Rs 1,180/kg, ~12% below Kaveri    [doc_001]  │
│   ⚠ assumption failed: "lead time holds near 21 days"                    │
│     delivered 23d → 34d → 45d across three quarters                      │
│                                         │                                │
│     ▼ what happened in between          │                                │
│     12-day stockout, hair oil 200ml, Aug 2025                            │
│     ~1,400 units estimated lost sell-through                             │
│     bhringraj serum launch deferred two months                [doc_011]  │
│                                         │                                │
│                                 superseded by                            │
│                                         ▼                                │
│                                         ████████████████████████████████ │
│                                         dec_002 · Kaveri Naturals        │
│                                         [ACTIVE]                         │
│                                         + contractual lead-time service  │
│                                           credit above 30 days           │
│                                         ✓ outcome: 26-day average, no    │
│                                           extract-attributable stockouts │
│                                                                          │
│  ─────────────────────────────────────────────────────────────────────   │
│  WHAT THE REPLACEMENT CHANGED                                            │
│  Not the supplier. The selection rule. dec_001 selected on quoted        │
│  lead time with no delivered history and no remedy; dec_002 requires     │
│  a contractual remedy. That is the transferable part.        → gl_002    │
│                                                                          │
│  ⓘ Asking "who was our supplier in March 2025?" returns dec_001 —        │
│    correctly, with this banner attached. It does not return Kaveri.      │
└──────────────────────────────────────────────────────────────────────────┘
```

`[switch axis]` re-renders the same chain on transaction time. On that axis the stockout
sits *before* Think9 records that the assumption failed — a gap of roughly a month between
the world changing and the organization noticing. That gap is a metric worth watching, and it
is invisible on any single-axis timeline.

### 2.4 Cross-brand precedent — the context-difference panel comes first

This is Dev's actual question, and the most dangerous surface in the product. A system that
says *"Vanya did X, so do X"* is worse than no system: it manufactures false confidence and
launders an n=1 result into a policy. Szulanski's finding that causal ambiguity — not
unwillingness — blocks internal transfer is the reason the panel is mandatory and the reason
it renders **above** the pattern, never below it.

```
┌──────────────────────────────────────────────────────────────────────────┐
│  CROSS-BRAND PRECEDENT                                                   │
│  For: Brewhaus autumn range · 4 SKUs · October 2026 · ~Rs 6L media       │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ⚠ READ THIS BEFORE THE PATTERN                                          │
│  ┌────────────────────────────────────────────────────────────────────┐  │
│  │ CONTEXT DIFFERENCES — your situation vs. where this was learned    │  │
│  │                                                                    │  │
│  │                      Where it was learned │ Brewhaus, Oct 2026     │  │
│  │  Category            personal care        │ functional beverages   │  │
│  │  Channel             D2C + marketplace    │ quick-commerce +       │  │
│  │                                           │ modern trade      ⚠   │   │
│  │  Brand awareness     near zero, measured  │ live since Mar 2026,   │  │
│  │                                           │ NOT MEASURED       ⚠  │   │
│  │  SKUs held back      4                    │ 3                      │  │
│  │  Media per SKU/mo    ~Rs 1.4L (5 SKUs)    │ ~Rs 1.5L (4 SKUs)  ⚠  │   │
│  │  Inventory life      does not expire in   │ perishable category —  │  │
│  │                      the launch window    │ UNVERIFIED         ⚠  │   │
│  │                                                                    │  │
│  │  ⚠ FOUR of these differences fall inside the originating          │   │
│  │    learning's own "may not hold" conditions. This is not a         │  │
│  │    close match.                                                    │  │
│  └────────────────────────────────────────────────────────────────────┘  │
│                                                                          │
│  gl_001 · generalized learning · ratified 2 Sep 2025 by Ananya Rao       │
│  ┌──────────────────────────────────────────────────────────────────┐    │
│  │ EVIDENCE STRENGTH: LOW · n=1                                     │    │
│  │ One brand, one category, one launch window, no counterfactual    │    │
│  │ arm. A prior to test, NOT a rule to apply.                       │    │
│  └──────────────────────────────────────────────────────────────────┘    │
│                                                                          │
│  THE PATTERN                                                             │
│  Where unaided awareness is near zero AND the acquisition budget is      │
│  small enough that splitting it puts per-SKU monthly media below         │
│  creative-test readability, concentrating spend behind one SKU buys a    │
│  faster creative learning rate than a simultaneous multi-SKU launch.     │
│                                                                          │
│  ⚠ WHAT DID NOT TRANSFER — even in the originating brand                 │
│  The assumption that sequencing SKUs compounds on the hero SKU's         │
│  audience. It did not. The second SKU needed its own creative cycle      │
│  and did not inherit the hero's conversion rate. If your plan for the    │
│  three held-back SKUs depends on inheriting the first one's audience,    │
│  that specific expectation has already been tested and failed.           │
│                                                                          │
│  ⓘ The readability floor this pattern turns on (~Rs 1.4L per SKU per     │
│    month) was recorded as an ESTIMATE and has never been validated.      │
│    Brewhaus at ~Rs 1.5L per SKU sits just above an unvalidated line.     │
│    (Our arithmetic on the recorded figures, not a measured finding.)     │
│                                                                          │
│  ─────────────────────────────────────────────────────────────────────   │
│  WHAT THIS SYSTEM IS NOT SAYING                                          │
│  It is not saying launch one SKU. On these differences it does not       │
│  have the basis for a recommendation, and it will not manufacture one.   │
│                                                                          │
│  WHAT WOULD RESOLVE IT                                                   │
│  ○ Measure unaided awareness for Brewhaus — the pattern's precondition   │
│  ○ Confirm shelf life against a 3-SKU hold-back window                   │
│  ○ Ananya Rao ratified this learning and knows its limits  [ask Ananya]  │
└──────────────────────────────────────────────────────────────────────────┘
```

The originating brand is not named to Dev unless he is entitled to see it; the panel above
renders the *conditions*, not the source brand's confidential specifics. Dev's entitlement to
`g_all` content means Vanya's marketing decision is in fact visible to him here — but the
panel is built so that it remains meaningful when the source is redacted, which is the
general case at 30 brands.

**The strongest thing this screen does is decline to recommend.** Four of six comparison rows
land inside `gl_001`'s own stated failure conditions, including the one the learning itself
flags — quick-commerce may reward range depth in a way marketplace does not, which is exactly
Rohan Desai's argument in the Brewhaus meeting. A product that produced a confident answer
here would be wrong, and would be *believed*.

### 2.5 Contradiction alert — flagged, routed, never adjudicated

```
┌──────────────────────────────────────────────────────────────────────────┐
│  ⚠ CONTRADICTION DETECTED — NOT RESOLVED                                 │
│  Raised automatically · not yet reviewed by a person                     │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  WHAT WAS FOUND                                                          │
│  An active brand decision rests on a policy that was superseded seven    │
│  months before that decision was taken.                                  │
│                                                                          │
│   dec_005  Solstice · "Clinically proven SPF 50 protection"  [DISPUTED]  │
│            front-of-pack copy, approved 19 Jan 2026,                     │
│            released to print 5 Feb 2026            [CONFIDENCE: LOW]     │
│            rationale cites ingredient-level evidence (3% ferulic         │
│            acid complex)                                      [doc_005]  │
│                     │                                                    │
│                     └── rests on ──►                                     │
│                                                                          │
│   dec_003  Claims substantiation standard v1              [SUPERSEDED]   │
│            ingredient-level evidence acceptable                          │
│            governed 22 Apr 2024 → 29 Jun 2025                 [doc_003]  │
│                     │                                                    │
│                     └── superseded 30 Jun 2025, seven months             │
│                         BEFORE dec_005 was taken, by ──►                 │
│                                                                          │
│   dec_004  Claims substantiation standard v2                  [ACTIVE]   │
│            "SPF numbers require in-vivo testing on the finished          │
│            formulation; there is no ingredient-level route."  [doc_004]  │
│                                                                          │
│  HOW THIS HAPPENED — the transition obligation                           │
│  dec_004 carried an assumption that all v1-era pack copy would be        │
│  re-reviewed before the next print run. That assumption is recorded      │
│  as NOT HOLDING. dec_005 is the instance.                     [doc_004]  │
│                                                                          │
│  ─────────────────────────────────────────────────────────────────────   │
│  WHAT THE SYSTEM IS NOT DOING                                            │
│  It is not concluding that the claim is non-compliant. That is a legal   │
│  determination about a live product in a regulated category, and it      │
│  requires a qualified human with the file in front of them.              │
│                                                                          │
│  ROUTED TO A NAMED PERSON — not a queue                                  │
│  → Neha Kulkarni · Legal Counsel · approver of both v1 and v2            │
│    Notified in Slack 10 Aug 2026, 09:14 · awaiting response              │
│    Escalates to Vikram Nair (CFO) if unacknowledged in 48h               │
│                                                                          │
│  ALSO NOTIFIED (context, no action requested)                            │
│  Kavya Iyer — approver of dec_005                                        │
│                                                                          │
│  [ Acknowledge ]  [ Not a conflict — record why ]  [ Open the evidence ] │
└──────────────────────────────────────────────────────────────────────────┘
```

Three properties are doing the work:

1. **The candidate pair was found deterministically** — same scope, overlapping validity, a
   dependency on a record with an expired validity range. That is a SQL query, testable and
   reproducible. Only the assessment of whether the pair *genuinely* conflicts involves a
   model, and only for a handful of candidates.
2. **`[ Not a conflict — record why ]` is a first-class button.** False positives are
   guaranteed. If dismissing one is harder than ignoring it, the alert channel dies within a
   month and takes the true positives with it. The recorded reason also becomes the training
   signal for the detector.
3. **It routes to Neha, not to `#legal`.** Unowned queues are where records go to die
   (`01 §6`). The escalation target is named in advance, not chosen during the incident.

### 2.6 Ratification queue — and one-click accept from Slack

Nothing enters authoritative memory without a named human. That control is the reason the
system can be trusted, and it is also the single largest recurring cost in the whole
programme (`10 §F9`, the `C_ratify` term). The design constraint follows directly:
**ratification must cost seconds, and it must happen where the person already is.**

```
┌──────────────────────────────────────────────────────────────────────────┐
│  RATIFICATION QUEUE · Arjun Mehta          3 waiting · oldest 1 day      │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────────┐  │
│  │ [PROVISIONAL — NOT YET PART OF MEMORY]        proposed 9 Aug 2026  │  │
│  │                                                                    │  │
│  │ PROPOSED DECISION                                                  │  │
│  │ Brewhaus will launch the four autumn SKUs simultaneously in        │  │
│  │ October as a single range campaign, subject to an internal         │  │
│  │ precedent check due 8 Aug.                                         │  │
│  │                                                                    │  │
│  │ EXTRACTED FROM   doc_008 · Brewhaus launch planning · 28 Jul 2026  │  │
│  │ CONFIDENCE       medium — the note says "tentative decision"       │  │
│  │ ⚠ EXTRACTOR FLAG  This may be a proposal, not a decision.         │   │
│  │                                                                    │  │
│  │ [ Accept ]  [ Edit ]  [ Not a decision ]  [ Wrong owner → route ]  │  │
│  └────────────────────────────────────────────────────────────────────┘  │
│                                                                          │
│  ⓘ Until accepted, this record is excluded from answers by default and   │
│    is labelled PROVISIONAL everywhere it appears when explicitly asked   │
│    for. It cannot be cited as precedent by another brand.                │
└──────────────────────────────────────────────────────────────────────────┘
```

The same item in Slack, where it will actually be dealt with:

```
┌──────────────────────────────────────────────────────────────────────────┐
│  Think9 Brain  APP                                       Today at 09:02  │
│                                                                          │
│  A decision may have been made in Brewhaus launch planning (28 Jul).     │
│  You are the owner for Brewhaus marketing decisions.                     │
│                                                                          │
│  > Launch the four autumn SKUs simultaneously in October as a            │
│  > single range campaign, subject to an internal precedent check.        │
│                                                                          │
│  Flagged: the note calls this "tentative". Confidence: medium.           │
│                                                                          │
│  [ ✓ Yes, that's the decision ]  [ ✎ Edit ]  [ ✗ Not a decision ]        │
│                                                                          │
│  ↳ 3 replies · why we think this   ·   Rohan Desai accepted 09:04        │
└──────────────────────────────────────────────────────────────────────────┘
```

| Design point | Why |
|---|---|
| Three buttons, no form | The measured cost of ratification is what determines whether memory stays alive. Five minutes per record and the queue is abandoned by week three. |
| `[ Not a decision ]` is as prominent as `[ Accept ]` | If rejecting is harder than accepting, the queue trains people to rubber-stamp — and rubber-stamped memory is worse than no memory, because it is trusted. |
| The extractor's own doubt is shown | "This may be a proposal, not a decision" tells the ratifier what to check. Hiding model uncertainty from the human whose job is to catch model errors is self-defeating. |
| The **edit diff** is captured | It is the highest-value training signal the system produces: a human correcting a specific extraction, in context. |
| `[ Wrong owner → route ]` | Misrouting is the most common queue-killer. One click to hand it to the right person, with the reason recorded. |

### 2.7 Abstention — a first-class answer, not an error

```
┌──────────────────────────────────────────────────────────────────────────┐
│  ← What have we agreed with quick-commerce platforms on damage claims?   │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  I don't have enough evidence to answer this.                            │
│                                                                          │
│  WHAT I LOOKED FOR                                                       │
│  Decisions and policies on quick-commerce damage or shrinkage terms,     │
│  across every brand and domain you can access, with no date limit.       │
│                                                                          │
│  WHAT I FOUND                                                            │
│  Nothing above the evidence floor. Two documents mention                 │
│  quick-commerce as a channel, neither records a decision about           │
│  damage terms. I am not going to assemble an answer out of that.         │
│                                                                          │
│  WHO WOULD KNOW                                                          │
│  → Kavya Iyer · Brand Lead, Solstice                                     │
│    Owns the only quick-commerce brand with a full year of trading        │
│  → Meera Joshi · Ops Manager                                             │
│    Named on every sourcing and supply decision in memory                 │
│  → Rohan Desai · Brand Lead, Brewhaus                                    │
│    Your own channel; may have live terms not yet recorded                │
│                                                                          │
│  [ Ask Kavya in Slack ]     [ Log this as a gap in memory ]              │
│                                                                          │
│  ⓘ Logging it tells us memory is missing something people need. Gaps     │
│    that get logged three times become a ratification priority.           │
└──────────────────────────────────────────────────────────────────────────┘
```

This screen is a feature, not a failure mode, and the visual treatment says so — same card
chrome, same weight, no red, no apology. In a system whose entire value is trustworthiness, a
confident fabrication is far more expensive than a useful refusal. The routing is the
transactive-memory directory layer doing its job: the expensive failure at 30 brands is not
that the answer doesn't exist, it's that Brand 17 doesn't know Brand 4 already has it.

The prototype's own history is the argument for taking this seriously: **abstention was
initially unreachable** because the stoplist omitted interrogatives, so *"What is our policy
on X?"* matched documents on the token *"what."* The system could always find "evidence" and
would therefore never abstain. That bug is invisible unless abstention is treated as a
behaviour you test for.

### 2.8 Permission boundary — the user sees nothing, and is told nothing

Dev Sharma asks a question whose answer lives in a leadership-only record.

```
┌──────────────────────────────────────────────────────────────────────────┐
│  ← When does a brand get shut down?                                      │
│    Dev Sharma · ABM · Brewhaus                                           │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  I don't have enough evidence to answer this.                            │
│                                                                          │
│  WHO WOULD KNOW                                                          │
│  → Rohan Desai · Brand Lead, Brewhaus — your brand lead                  │
│  → Vikram Nair · Chief Financial Officer                                 │
│                                                                          │
│  [ Ask Rohan in Slack ]     [ Log this as a gap in memory ]              │
└──────────────────────────────────────────────────────────────────────────┘
```

The same question, from Priya Raghavan, who is a member of Leadership:

```
┌──────────────────────────────────────────────────────────────────────────┐
│  ← When does a brand get shut down?                                      │
│    Priya Raghavan · Head of Sourcing · also Leadership                   │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  dec_008 · portfolio · org                    [ACTIVE] [RESTRICTED]      │
│  A brand enters formal 60-day review if contribution margin remains      │
│  below 18% for three consecutive quarters after month 18 from launch.    │
│  Assessment must include contracted supply unwind cost.       [doc_009]  │
│  … full card …                                                           │
└──────────────────────────────────────────────────────────────────────────┘
```

**What is absent from Dev's screen is the whole point.** There is no "3 more results hidden,"
no greyed-out row, no lock icon, no "you don't have access to some sources." Every one of
those is a disclosure: it confirms to Dev that a shutdown policy *exists*, that it is
*written down*, and roughly *where*. In an organization where brand wind-downs are
career-affecting news, that inference is itself the sensitive fact.

The rule, stated as an invariant:

> **A user's screen must be indistinguishable between "this does not exist" and "this exists
> and you cannot see it."**

This is why permission lives in the query predicate rather than in a post-filter. Content Dev
cannot see never enters the model's context window, so there is no downstream stage that
*could* leak a count. The prototype ships that as a test, with a **negative control** proving
Priya *can* see `dec_008` — without it, the exclusion tests would pass vacuously if retrieval
were simply broken. That control is the difference between a test and a comfort blanket.

One honest limit: the *routing* list in Dev's abstention names Vikram Nair, the CFO. That is
a directory fact drawn from role and org structure, not from the restricted record, and it
does not tell Dev that a policy exists — it tells him who covers the topic. If Think9 judges
even that too revealing for some domains, routing suppression is a per-domain configuration,
not a code change.

---

## 3. Information hierarchy — the first three seconds

A person scanning a decision card in a meeting has about three seconds before they either
trust it or start reading the source documents anyway, at which point the product has failed.

| Tier | Rendered | Content |
|---|---|---|
| **0–3 seconds** | Always visible, above the fold, no interaction | The decision sentence · status badge · confidence · the date it governs from · brand |
| **3–20 seconds** | Visible on the card, scanned | WHY (≤ 3 sentences) · alternatives with reasons · assumption **states** — the glyph and label, not the full text · outcome if one exists · people |
| **On expand** | One click | Full assumption text and dates · cited passages in situ · lineage view · confidence basis · audit trail · "would we decide this the same way today" |
| **On demand** | Deliberate navigation | Source documents · the raw Slack thread · every prior version of the record |

Two rules govern what is allowed to be promoted:

- **Bad news is never demoted.** A failed assumption, a `[DISPUTED]` status, a LOW evidence
  strength, or an unresolved contradiction is tier 0 or 1 regardless of how it affects the
  card's readability. The moment negative signal is one click further away than positive
  signal, the interface has started selling.
- **Nothing is promoted for being interesting.** Tier assignment is by field, fixed in the
  component, not chosen per answer by a model. A layout the model can influence is a layout
  an injected document can influence.

---

## 4. UX principles, each with the reason it exists

### 4.1 Confidence is displayed, never implied

Every card carries an explicit confidence field with a `why?` affordance that names the
basis: number of independent sources, whether an outcome was recorded, whether assumptions
are current, and whether any dependency is superseded.

**Why:** the alternative is that confidence gets encoded in prose hedging — "it appears
that," "likely" — which readers systematically misread and which cannot be measured,
regression-tested, or aggregated. A stated field can be evaluated. Fluent hedging cannot.

### 4.2 Evidence strength is stated plainly — if n=1, the card says n=1

`gl_001` renders `EVIDENCE STRENGTH: LOW · n=1` inside a bordered block above the pattern, in
the same type size as the pattern itself.

**Why:** a generalized learning is the highest-leverage and highest-risk object in the system.
It is designed to travel between brands and to be acted on by someone with no connection to
the original context. Presenting a single uncontrolled observation in the same visual register
as a validated finding is how an organization cargo-cults itself into thirty copies of one
mistake. The prototype's `evidence_note` — *"a prior to test, NOT a rule to apply"* — is UI
copy, not a data comment.

### 4.3 Uncited claims are suppressed, not disclaimed

If the synthesis stage produces a sentence that cannot be mapped to a retrieved passage, the
sentence does not render. There is no "this part is unverified" styling.

**Why:** a disclaimer transfers the verification burden to the reader, who will not carry it —
particularly in the meeting-room context this product is used in. Suppression keeps the
burden in the system, where it is testable: "zero uncited assertions" is a build gate, and the
card reports its own citation coverage (`0 uncited claims in this card`). The cost is real —
occasionally a true and useful sentence is dropped — and it is the right trade for a product
whose only asset is being believed.

### 4.4 No auto-rendered markdown images, and no external links

This is a security control that happens to live in the presentation layer. It is not a style
preference and it is not negotiable for cosmetic reasons.

**The documented attack:** Think9 Brain ingests Slack, Drive, and transcripts across 30
brands, including channels contractors and partners can post into. That content is
attacker-authorable and it will enter a context window. The published Slack AI case
(PromptArmor, 2024) is directly on point: an attacker posts injection text in a public channel
they alone inhabit; it is retrieved into the same context as a victim's private data; the
model is induced to emit a link or image whose URL carries the stolen data as a parameter. If
the client auto-renders it, **the victim's browser silently makes the request and the
exfiltration completes with no click and no visible sign.** Slack declined the report,
calling the retrieval scope intended behaviour — so the risk cannot be delegated to the
platform.

**How the prototype enforces it, concretely:**

- Response headers set `Content-Security-Policy: default-src 'self'; img-src 'none'; …`.
  `img-src 'none'` rather than `'self'` because there is no legitimate image in this product
  and a blanket denial has no exceptions to get wrong.
- The frontend builds every node through a DOM helper that assigns `textContent`. There is no
  `innerHTML` with interpolated content anywhere in the codebase, so injected markup is
  rendered as the literal characters an attacker typed.
- A test asserts the header is present, so removing it fails the build rather than quietly
  reopening the channel.

Together these mean the browser has no mechanism to fetch an attacker-chosen URL even if the
model is fully compromised — the third leg of the lethal trifecta, egress, is removed at the
client. The user-visible cost is that citations open as in-app evidence panels rather than as
outbound links, which is a mild inconvenience and a very large reduction in blast radius. We
limit blast radius; we do not claim immunity.

### 4.5 Provisional records are labelled everywhere they appear

`[PROVISIONAL — NOT YET PART OF MEMORY]` renders in the queue, in search results, in Slack
unfurls, and on any deep link. Provisional records are excluded from answers by default and
can never be cited as cross-brand precedent.

**Why:** the failure mode is a record that is provisional in the queue and indistinguishable
from ratified everywhere else — at which point human ratification has become theatre while
still costing the organization its per-record labour. The label has to be attached to the
component that renders the record, not to the screen, so that no new surface can accidentally
omit it.

### 4.6 The system flags contradictions; it never adjudicates

**Why:** adjudication is where a decision-support tool becomes a decision-maker, and it is
where liability changes hands. "This SPF claim is non-compliant" is a legal conclusion about a
live product in a regulated category. Getting it wrong in either direction is expensive:
false confidence ships a non-compliant pack, false alarm burns Legal's attention until they
mute the channel. The system's job is to put the right evidence in front of Neha Kulkarni
faster than the print deadline arrives. That is the whole job.

### 4.7 Never hint that hidden results exist

**Why:** covered in §2.8. Result counts, greyed rows, and lock icons are all disclosures about
restricted content. The invariant — a screen must be indistinguishable between "does not
exist" and "exists and is hidden" — is enforced by predicate-level filtering rather than by UI
discipline, because UI discipline erodes and a query predicate does not.

---

## 5. Empty states and cold start — the system is least useful on day one

This deserves its own section because it is the most likely way the product dies, and because
the honest version is more persuasive than the optimistic one.

On day one there are almost no ratified decisions. A new employee asks the two questions they
most want answered and gets abstention twice. They conclude the tool is empty, and they do not
come back — and the recovery cost of a second first impression is far higher than the cost of
setting expectations correctly the first time.

**Six responses, in order of importance:**

1. **Show coverage before the query, not after.** The search surface states what is in memory
   — which domains, which brands, which date range. A user who knows sourcing is covered and
   packaging is not will ask a question the system can answer, and will trust the boundary
   when they hit it.
2. **Seed from real incidents, not from a demo corpus.** Day 1 of the roadmap collects
   classified real incidents from the business. Those become the first queries, which means
   the first users ask questions the system was populated to answer.
3. **Make abstention useful rather than empty.** §2.7 — the answer to "nothing in memory" is a
   name and a Slack button, which is a better outcome than the status quo of not knowing whom
   to ask. **This is the property that makes the cold-start period survivable:** the directory
   layer works from headcount and org structure on day one, before any decision has been
   ratified.
4. **Log the gap and close the loop.** A logged gap is a demand signal. A question asked three
   times becomes a ratification priority, and the person who logged it is told when it is
   filled. That is the mechanism that converts a frustrating query into a returning user.
5. **Never simulate depth.** No "based on general best practice," no confident answers from
   two weak documents. Every fabricated answer during the cold-start period costs more trust
   than it buys usage.
6. **Run the cheap test before building.** The proposal recommends putting a decision schema
   in a Notion database and seeing whether anyone maintains it for a month. If nobody ratifies
   when it costs thirty seconds, no interface design will save the project.

Other empty states, each with a distinct treatment — because collapsing them into one generic
message destroys the information the difference carries:

| State | Rendered as |
|---|---|
| No decision exists on this topic | Abstention + routing (§2.7) |
| A decision exists but no outcome yet | The card renders with `OUTCOME — not yet recorded · expected by <date> · owner <name>` |
| A decision exists but you cannot see it | Identical to "no decision exists." By design (§2.8) |
| Evidence exists but only in provisional records | Abstention, with "1 provisional record is awaiting ratification by Arjun Mehta" |
| The question is not a decision question | "That's a document question — here is search," with a handoff to the retrieval product Think9 bought |

---

## 6. Proactive vs on-demand precedent

The Brewhaus case is the argument for proactive surfacing and simultaneously the argument for
delaying it. Dev had to know to ask. Rohan, who had been on the brand since inception, did not
know there was anything to ask about. On-demand retrieval only helps the person who already
suspects a precedent exists — which is precisely the person who needs it least.

**And yet proactive surfacing ships in Phase 3, not the MVP.** The sequencing is deliberate:

| | On-demand (MVP) | Proactive (Phase 3) |
|---|---|---|
| Trigger | User asks | A decision-shaped artifact appears in a watched surface |
| Cost of being wrong | Low — user shrugs, refines the query | **High** — an interruption that was not wanted, in a channel people can mute permanently |
| Prerequisite | Retrieval works | Retrieval is *trusted*, with a measured false-positive rate |
| Failure mode | Under-use | Muting — which is unrecoverable, and takes the true positives with it |

The rule: **a wrong proactive suggestion costs far more than a wrong answer to an explicit
question.** The gating metric is the false-positive rate at which people mute it, measured on
a small opt-in cohort before any wider rollout. The MVP's honest middle ground is a *pull*
affordance in the place where the decision is being made — a Slack shortcut on a thread
("check memory for this"), which requires intent but not the knowledge that a precedent
exists.

---

## 7. The Slack surface

Slack is not a secondary channel. A separate destination people must remember to visit is the
standard way these systems die, and the roadmap tracks query volume originating *outside* the
Brain UI as the adoption metric that actually matters.

Four Slack interactions, and nothing else:

| Interaction | Behaviour |
|---|---|
| `/brain <question>` | Answer card as a Block Kit message, **ephemeral by default** — visible only to the asker, so the permission boundary is not broken by a well-meaning share into a channel with a different membership |
| Message shortcut → *Check memory for this* | Runs the thread through retrieval; returns precedent or abstention in-thread |
| Ratification prompt (§2.6) | DM to the named owner, three buttons, no form |
| Contradiction routing (§2.5) | DM to the named person with the evidence, plus a 48h escalation to a named fallback |

Two constraints that are easy to get wrong:

- **Ephemeral by default, with an explicit `[ Share to channel ]`** that re-runs the
  permission check against the channel's membership and drops anything a member cannot see.
  Posting a permission-scoped answer into a channel is the most likely accidental-disclosure
  path in the entire product, and it comes from a helpful user, not an attacker.
- **Unfurls are text-only.** The same `img-src 'none'` reasoning applies (§4.4); a link
  preview is a fetch, and a fetch is an egress channel.

---

## 8. Accessibility

Treated as a correctness requirement, since a decision surface that cannot be read reliably
produces wrong decisions.

| Requirement | Implementation |
|---|---|
| **Never colour alone** | Every status carries a text label *and* a glyph: `[ACTIVE]`, `[SUPERSEDED]`, `⚠ FAILED`, `? NEVER VALIDATED`, `✓ HOLDS`. The mockups above are legible in pure monochrome, which is the test. |
| Contrast | WCAG 2.2 AA minimum for all text, including badges and the muted `ⓘ` guidance lines, which are the ones usually failed |
| Keyboard | Full path with no pointer: search → scope controls → result → expand card → cited passage → back. Ratification is `Enter` to accept and `Esc` to defer, since it is a repeated high-volume action |
| Screen readers | Cards are `<article>` with a heading per field, not a `<div>` soup. Status and confidence are announced with the decision sentence, not left as trailing decoration a screen-reader user reaches last |
| Focus | Visible focus ring on every interactive element; focus moves into an expanded panel and returns to the trigger on close |
| Motion | No animated transitions on evidence or status; `prefers-reduced-motion` respected everywhere else |
| Density | The card is readable at 200% zoom without horizontal scrolling — the actual condition many people read it under |
| Language | Plain-English field labels. "Superseded by," not "wasRevisionOf" — the ontology is internal vocabulary and must not leak into the UI |

---

## 9. What we deliberately did not design

| Not designed | Why |
|---|---|
| A free-form conversational agent | The answer object has nine mandatory fields; conversation hides which ones are empty |
| Auto-generated charts or dashboards from decision data | There is no population large enough for a chart to mean anything until Phase 3. A chart over eight records is decoration that reads as evidence |
| Model-authored layout | A layout the model can influence is a layout an injected document can influence (§3) |
| An "AI confidence" percentage | A number to two decimal places implies a calibration we have not demonstrated. Three named bands with a stated basis are honest; `87.3%` is not |
| A mobile app | Responsive web is sufficient, and every additional surface is another place a permission or provisional label can be omitted |
| Editing memory from search results | Writes go through the ratification path or they do not happen. One write path, one audit trail |

---

**Next:** [`13-demo-script.md`](13-demo-script.md) — the five scenarios, traced end to end
against the running prototype.
