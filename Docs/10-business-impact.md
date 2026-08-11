# 10 — Business Impact: A Measurement Model, Not a Promise

**Status of this document.** This is a *measurement model*. It contains no forecast of savings,
no percentage improvement, and no rupee figure. Every quantity is a named variable that Think9
populates from its own baseline. Where a number appears, it is either (a) arithmetic we performed
and label as ours, or (b) a published finding traced to a primary source in `research/sources.md`
and labelled with its confidence level.

**Why we refuse to forecast.** A proposal that opens with "40% faster decisions" is making a claim
about Think9's current cycle time that nobody at Think9 has measured. The reviewer's correct
response is to discount the entire document. The defensible position is narrower and more useful:
*here is the instrument, here is how you take the baseline before we build anything, and here is
the threshold below which this programme does not pay for itself and should be stopped.*

Labels used throughout: **FACT** (primary source read), **INFERENCE** (reasoned from verified
facts or corroborated secondarily), **OURS** (our own arithmetic), **TO MEASURE** (a variable
Think9 populates).

---

## 1. Defining Decision Velocity

> **Decision velocity** is the rate at which an organization converts a recognized problem into an
> executed, recorded, and learned-from decision — measured as elapsed time *and* consumed effort,
> at a held-constant or improved decision quality.

Three properties of that definition are load-bearing:

1. **It is not latency alone.** Elapsed time can be cut by deciding badly and fast. Velocity that
   is not conditioned on quality is a vanity metric. This is why the KPI schema below is Bain's
   four dimensions, not a stopwatch.
2. **It terminates at *learning*, not at *approval*.** A decision that is made quickly and never
   recorded contributes nothing to the next decision. In a 30-brand portfolio the compounding term
   is precedent reuse, and precedent only exists if the loop closes.
3. **It is a per-decision-class measure.** Supplier switch, claim approval, pricing change and
   packaging revision have structurally different cycle times. Aggregating them into one
   organizational average destroys the signal. Measure by class.

### The speed-versus-quality objection, answered honestly

The standard objection is that a system built to accelerate decisions trades rigour for speed. The
evidence points the other way:

| Finding | Source | Label |
|---|---|---|
| Respondents reporting **fast** decision-making were **1.98× more likely** to also report **high-quality** decisions (n=1,259) | McKinsey, *Three keys to faster, better decisions*, 2019 | **INFERENCE** — mckinsey.com refused automated fetch; corroborated via multiple independent citing sources |
| Top-quintile decision performers show total shareholder returns roughly **6 percentage points** higher (~800 companies) | Bain, *Decision Insights #1*, 2011 | **FACT** — fetched and read |

Speed and quality behave as complements, not as a trade-off. That is the strategic backbone of the
whole proposal — and it is an *association across respondents*, not a demonstrated causal effect of
any tool.

### The boundary condition we state rather than hide

Judge & Miller (1991, *AMJ* 34(2)) found, verbatim, that *"decision speed was associated with higher
performance **only in high-velocity environments**."* (**FACT** — abstract fetched verbatim.)

This is a real constraint on the business case, and we state it plainly: **decision velocity is not
universally valuable.** It pays where the environment moves faster than the decision cycle. India's
D2C consumer market — short product cycles, fast channel shifts, compressed competitive response —
plausibly qualifies, but *Think9 should verify that its own decision classes are high-velocity
before assuming the finding transfers.* For a slow-moving decision class (a multi-year
manufacturing partnership, a trademark strategy), the argument for velocity is weak and the value
of this system is institutional memory, not speed. Those are different value propositions and
should be measured separately.

### Why portfolio scale changes the arithmetic

Brooks' coordination-path formula is `P(n) = n(n−1)/2` (**FACT** for the formula).

**OURS (our arithmetic, clearly labelled):** at n = 30 brands, `P(30) = 435` pairwise
brand-to-brand coordination paths. A shared centre running 30 brands does not carry 30× the
coordination load of one brand; it carries something closer to the square.

This is used for one purpose only: to explain why per-brand knowledge tooling does not compose into
portfolio knowledge. **It is not a savings claim.** We do not assert that any number of those 435
paths is eliminated. A single central layer replaces pairwise reconstruction with a hub lookup —
whether that materializes as measurable effort reduction is exactly what the baseline protocol in
§4 exists to determine.

---

## 2. The Eight Stages — and where AI cannot help

Decision cycle time decomposes into eight stages. The honest content of this table is the last
column.

| # | Stage | What it is | Dominant latency driver | Where AI reduces latency | Where AI **cannot** |
|---|---|---|---|---|---|
| 1 | **Decision Discovery** | Recognizing a decision is required, and who owns it | Nobody notices; ownership ambiguity; the issue sits in a thread | Detect decision-shaped discussion in Slack/transcripts and flag unresolved or unowned threads; surface that a sibling brand is deciding the same thing now | Cannot create accountability, assign priority, or make anyone care. If no human owns it, flagging it changes nothing |
| 2 | **Context Retrieval** | Reconstructing what is already known: prior decisions, rationale, constraints, who was involved | Precedent is unstructured, scattered, and only reachable by asking a senior person | **The primary target.** Assemble the prior decision, its rationale, rejected alternatives, evidence and lineage in one retrieval, under existing permissions | Cannot retrieve what was never externalized. Tacit judgement, hallway calls, and unrecorded reasoning are not in the corpus at any quality of retrieval |
| 3 | **Evidence Gathering** | Acquiring *new* data: assays, supplier quotes, consumer tests, market reads | Physical-world and third-party lead times | Prevent duplicate collection by surfacing evidence another brand already produced; identify which evidence class the decision actually requires | **Cannot compress physical time.** A stability test takes as long as it takes. A supplier replies when the supplier replies. This stage is largely irreducible and must be excluded from any speed claim |
| 4 | **Alternative Evaluation** | Generating options and comparing them | Options are re-derived from scratch; prior rejections are invisible | Surface previously-considered alternatives *and the recorded reason for rejection*; retrieve outcomes of comparable choices; structure the comparison | Cannot supply strategic taste, brand fit, or risk appetite. Cannot resolve a genuine values trade-off — that is what an accountable human is for |
| 5 | **Stakeholder Coordination** | Aligning the people who must agree | Calendars, availability, repeated re-explanation of background, org politics | Compress the pre-read so everyone arrives with the same context; identify *who actually needs to be present* via the who-knows-what directory; remove the "what's the background again?" round-trip | Cannot schedule people, cannot manufacture trust, cannot remove a stakeholder who insists on being consulted. Most coordination latency is social and remains |
| 6 | **Approval** | The accountable person commits | Approver queue depth; insufficient brief; unclear reversibility | Package a complete decision brief with evidence and provenance; route by reversibility so two-way doors take a lightweight path (Bezos, 2016 shareholder letter — **FACT**) | Cannot hold accountability and must not approve. Automating approval converts a decision-support system into an unaccountable one |
| 7 | **Execution** | Turning the decision into action | Handoff loss; the people executing never saw the rationale or constraints | Propagate the decision, its constraints and its assumptions to executors; detect divergence between what was decided and what is happening | Cannot do the work. Cannot manage a supplier, run a campaign, or ship a SKU |
| 8 | **Learning** | Recording the actual outcome and closing the loop | The AAR "follow-up" phase is the one organizations skip (TC 25-20 — **FACT**) | Prompt for outcome capture at the right moment; prefill from operational data; detect that expected and actual outcomes diverged and flag the assumption that broke | Cannot force candour. Honest outcome capture is an incentive-design problem: TC 25-20's lesson is that candour survives only because the ritual is structurally separated from performance evaluation |

### The Amdahl constraint on any speed claim

**Formula F1 — upper bound on cycle-time reduction.**

```
ΔT_max = Σ_i ( f_i × δ_i )      for i = 1..8,   Σ_i f_i = 1
```

| Variable | Meaning | How obtained |
|---|---|---|
| `f_i` | Share of mean decision cycle time spent in stage *i*, for a given decision class | **TO MEASURE** — §4 time-and-motion |
| `δ_i` | Maximum proportional latency reduction achievable in stage *i* | **TO MEASURE** — post-deployment, per stage |

The consequence is the most important honest statement in this document: **if Context Retrieval is
a small share of Think9's cycle time, then even eliminating it entirely produces a small change in
cycle time.** Stages 3 (physical lead times) and 5 (human coordination) are largely outside the
system's reach. Any claim about total decision speed must be bounded by `Σ f_i` over the stages the
system actually touches — which is why §4 measures `f_i` *before* anything is built.

Note the asymmetry that follows: **effort** (person-hours consumed) is far more reducible than
**elapsed time**, because effort concentrates in stages 2 and 4 while elapsed time concentrates in
stages 3 and 5. This is the single most useful structural insight for setting expectations, and it
is why the KPI schema leads with effort.

---

## 3. KPI Schema — Bain's four dimensions

Bain's *Decision Insights #1* (2011, ~800 companies, **FACT**) decomposes decision effectiveness
into four dimensions. We adopt them unchanged rather than inventing a framework.

| Dimension | Bain's question | Think9 Brain's mechanism | Instrumentability |
|---|---|---|---|
| **Quality** | Do we make the right calls? | Evidence coverage, rejected-alternative visibility, contradiction flagging, temporal validity | Hard — quality is knowable only in hindsight, via outcome backfill. Use reversal rate and outcome capture as lagging proxies, never as release gates |
| **Speed** | Do we decide fast enough? | Context retrieval collapses stage 2; pre-read compression touches stage 5 | Moderate — measurable per decision class, but bounded by F1 |
| **Yield** | Do decisions translate into action? | Decision propagation to executors; drift detection between decision and execution | Moderate — requires linking a decision record to an operational artifact (PO, campaign, SKU change) |
| **Effort** | What does it cost us to decide? | Elimination of repeated precedent reconstruction and duplicated experiments | **Highest.** Directly instrumentable from search sessions, query logs, and time-and-motion |

**Effort is the dimension to lead with, and the reason is not rhetorical.** It is the most
under-instrumented of the four in most organizations — nobody logs how many person-hours went into
reconstructing why a supplier was dropped — and it is the one where a context layer has the most
direct mechanical effect. It is also the only one of the four that can be measured *before* any
outcome is known, which makes it the only dimension that can produce evidence inside a single
quarter. Quality and yield resolve on a much longer horizon.

---

## 4. Baseline Measurement Protocol

This runs **before** the build, not after. Without it, no improvement is provable and the entire
programme rests on assertion.

### 4.1 Phase 0 — Define the decision unit (weeks 0–2)

Nothing can be counted until a decision is defined operationally. Proposed definition, to be
ratified by Think9:

> A **countable decision** is a commitment that (a) has a named accountable owner, (b) allocates
> money, people, or brand exposure, (c) closed at least one alternative, and (d) would require an
> explicit reversal to undo.

Then build a **decision census** by class: for each of *sourcing, legal, product, marketing,
pricing, ops, org*, enumerate decisions taken in a trailing quarter across a stratified sample of
brands. This produces the sampling frame and the first estimate of **D**.

### 4.2 Phase 1 — Time-and-motion (weeks 2–6)

Four instruments, deliberately triangulated, because each is biased in a different direction.

| Instrument | Method | Yields | Known bias |
|---|---|---|---|
| **Decision diary** | Owners log start/end timestamps per stage for every decision they own, via a lightweight form (≤60 seconds/entry) | `f_i`, cycle time, D | Under-logging; owners forget stage boundaries; participation decays after week 2 |
| **Experience sampling** | Random prompts 3×/day to a sampled cohort: "are you reconstructing context for a decision right now? for how long so far?" | R, and the share of the working week in stage 2 | Interruption effect; small-sample noise |
| **Structured retrospective interview** | 45-minute walkthrough of 3 recently-closed decisions per participant, reconstructing the stage timeline against calendar and Slack artifacts | Cross-check on diary `f_i`; identifies unlogged rework | Recall bias, systematically *under*-reporting effort |
| **Shadowing** | Direct observation of a small number of decisions end to end | Ground truth for calibrating the other three | Expensive; Hawthorne effect; n is necessarily small |

**Do not run a single self-report survey and call it a baseline.** Self-report alone is exactly the
methodology that produced the folklore statistics we rejected in `research/sources.md` §0.

**Sample size.** We deliberately do not state one. The correct procedure: run a two-week pilot to
estimate the *variance* of R within each decision class, then power the study on the observed
variance and a **pre-registered minimum detectable effect** — the smallest Δ that would still clear
the break-even threshold in F10. Pre-register the MDE before collecting data; otherwise the study
will find whatever effect is convenient.

### 4.3 Phase 2 — Control design

Two options, and we recommend the second.

| Design | How | Strength | Why we do / don't recommend |
|---|---|---|---|
| **Parallel RCT** | Randomize brands to treatment/control; control never receives access during the trial | Cleanest counterfactual | Politically infeasible (you are withholding a tool from a P&L owner) and leaky — people move between brands and will share answers |
| **Stepped-wedge cluster rollout** ✅ | Randomize *brands* (not individuals) to crossover dates. Every brand eventually gets access; the order is randomized. Brands not yet crossed over serve as concurrent controls | Preserves a counterfactual while guaranteeing universal rollout; controls for secular trends because comparisons are within-period | **Recommended.** It matches how an enterprise tool actually rolls out, and the randomized order is the thing that makes Δ causal rather than anecdotal |

**Unit of randomization must be the brand, not the person.** Within a brand, contamination is
certain: a teammate with access will simply answer the question for a teammate without it, which
biases Δ toward zero and makes the trial unable to detect a real effect.

### 4.4 Phase 3 — Post-measurement

Re-run the *identical* Phase 1 instruments during the post-crossover window. Any change of
instrument between baseline and follow-up invalidates the comparison. Δ is then the
difference-in-differences estimate between crossed-over and not-yet-crossed-over brands, not a
before/after difference (which would absorb every seasonal and market effect into the treatment).

### 4.5 Threats to validity, and the mitigation for each

| Threat | Mechanism | Mitigation |
|---|---|---|
| **Novelty effect** | Usage and enthusiasm spike then decay | Measure Δ at 30, 90 and 180 days post-crossover; report the 180-day figure as headline |
| **Hawthorne** | Being measured changes behaviour | Measure control brands with the same instruments and intensity |
| **Selection** | Early-adopter brands differ systematically | Randomize crossover order; do not let brands volunteer |
| **Self-report inflation** | Participants over-report savings from a tool leadership visibly wants | Weight instrumented timestamps over self-report; use shadowing to calibrate |
| **Regression to the mean** | Baseline collected during an unusually bad period | Baseline over a full quarter; compare like-for-like periods |
| **Survivorship in the log** | Only successful queries get logged | Log abstentions and zero-result queries as first-class events |
| **Attribution** | Cycle time improves for unrelated reasons (a reorg, a new PLM system) | Difference-in-differences against concurrent controls; maintain a change log of confounding org events |

---

## 5. The Formulas Think9 Populates

Every variable below is **TO MEASURE**. No default values are supplied, deliberately — a "typical
industry value" here would be a fabricated number wearing a lab coat.

### F2 — Theoretical context-reconstruction hours saved

```
H_ctx = D × R × Δ
```

| Variable | Definition | Source |
|---|---|---|
| `D` | Decisions per year requiring precedent research | Decision census (§4.1) |
| `R` | Current mean person-hours of context reconstruction per such decision | Time-and-motion (§4.2) |
| `Δ` | Proportional reduction in R — **MEASURED via stepped-wedge, never assumed** | §4.3 / §4.4 |

### F3 — Realized hours (the number that is actually true)

```
H_real = D × R × Δ × A × ρ
```

| Variable | Definition | Source |
|---|---|---|
| `A` | Adoption: share of qualifying decisions where the Brain is actually consulted | Query logs joined to the decision census |
| `ρ` | Usable-answer rate: share of consultations returning an answer the user accepted and used | Session outcome instrumentation (§6) |

**F2 is the ceiling; F3 is the reality.** Presenting F2 as the business case is the standard way
enterprise AI ROI models mislead. If `A = 0.3` and `ρ = 0.6`, the realized figure is 18% of the
theoretical one. Report F3.

### F4 — Monetization, with the honest caveat

```
V_ctx = H_real × C_h
```

`C_h` = fully-loaded hourly cost of the roles performing the reconstruction (**TO MEASURE** from
Think9 payroll, by role band).

**The caveat that must accompany this line.** Hours saved are *capacity*, not cash. They become
cash only if Think9 (a) avoids a hire it would otherwise have made, or (b) redeploys the hours to
revenue-generating work and can show it. Absent (a) or (b), `V_ctx` is a capacity figure and must
be labelled as such in any board material. Presenting recovered hours as savings is the most common
overstatement in this category of proposal.

### F5 — Duplicated-work avoidance

```
H_dup = N_dup × E_dup × Δ_dup
```

`N_dup` = repeated decisions or re-run experiments per year identified as duplicative;
`E_dup` = mean person-hours consumed per duplicate instance;
`Δ_dup` = measured share prevented.

`N_dup` is measurable retrospectively *today*, before any build: audit a quarter of experiments
across brands and count genuine repeats. This is the single cheapest baseline to collect and the
most persuasive to a sceptical reviewer, because it requires no tooling.

### F6 — Reversal-cost avoidance

```
V_rev = N_rev × K_rev × Δ_rev
```

`N_rev` = decisions per year reversed *because context was missing* (not reversed because the world
changed — that is a healthy reversal);
`K_rev` = cost per such reversal: rework hours + written-off spend + inventory impact;
`Δ_rev` = measured reduction.

**Measurement discipline:** `K_rev` must be signed off by Finance **per instance**, not estimated
as an average. Averages here are where fabricated ROI enters.

### F7 — Onboarding ramp

```
V_onb = N_hires × (T_before − T_after) × P_gap × C_m
```

`N_hires` = relevant hires per year; `T_before`, `T_after` = months to target performance,
before/after; `P_gap` = mean productivity shortfall during ramp, expressed as a fraction of full
productivity (**TO MEASURE** — likely the least reliable variable in this document); `C_m` =
fully-loaded monthly cost.

Reference point, used as *mechanism* and not as a Think9 benchmark: Gallup reports new employees
typically take around **12 months** to reach peak performance potential (**FACT** — quoted from
Gallup's primary page). This is a **US figure**; no India-specific ramp data was verified in our
research, and Think9 must measure `T_before` itself.

### F8 — Coordination surface (context, not savings)

```
P(n) = n(n−1)/2     →     P(30) = 435
```

**OURS.** Used only to argue why a central layer is structurally different from 30 local ones. **No
saving is claimed from this formula.**

### F9 — Net value, including the cost everyone omits

```
Net = (V_ctx + V_dup + V_rev + V_onb) − (C_build + C_run + C_ratify + C_change)
```

```
C_ratify = N_prov × t_rat × C_h
```

`N_prov` = provisional decision records generated per year; `t_rat` = mean human minutes to review
and ratify one.

**`C_ratify` is the term that kills naive ROI models.** The architecture requires that nothing
enters authoritative memory without a named human ratifying it (design principle P2). That is a
real, recurring, per-record labour cost, and it scales with extraction volume. A proposal that
omits it is describing a system that will silently become a document graveyard — see
`11-risks-and-guardrails.md`. `C_change` covers training, permission-hygiene remediation, and
change management, and it is not small.

### F10 — The falsification threshold

Solve F9 for the Δ at which the programme breaks even:

```
Δ_be = (C_build + C_run + C_ratify + C_change) / (D × R × A × ρ × C_h)
```

**This is the most important formula in the document.** It converts the proposal into a falsifiable
claim: compute `Δ_be` from the baseline *before building*, then measure Δ after the stepped-wedge
rollout. **If measured Δ < Δ_be, the programme does not pay back and should be stopped or
rescoped.** We commit to that test in advance rather than reverse-engineering a justification
afterwards.

---

## 6. KPI Catalogue

| KPI | Definition | How measured | Instrumentation source | How it will be gamed |
|---|---|---|---|---|
| **Time-to-context** | Elapsed time from question asked to decision-ready context in hand | Timestamp delta: query submitted → user marks context sufficient / copies out / opens the decision card's evidence | Application telemetry; session events | Optimized by returning fast, shallow answers. **Always pair with evidence coverage and ρ** — never report alone |
| **Time-to-decision** | Stage 1 → Stage 6 (discovery to approval) elapsed time | Decision record `created_at` → `approver` sign-off, cross-checked against diary timestamps | Decision record lifecycle events | Owners create the record late so the clock starts near approval. Detect via gap between first Slack mention and record creation |
| **Decision cycle time** | Stage 1 → Stage 8 (discovery to outcome captured) | Full lifecycle span, per decision class | Decision record + outcome backfill | Records closed without outcome to stop the clock. Require `actual_outcome` non-null before a record counts as closed |
| **Repeated-question rate** | Share of queries that are semantic near-duplicates of a query answered for someone else within the trailing N days | Embedding-similarity clustering over the query log, threshold pre-registered | Query log | Falls artificially if people stop using the system. **Report only as a ratio against total query volume**, never as an absolute count |
| **Repeated-decision rate** | Share of new decisions whose problem statement materially matches a prior decision in another brand or period | Similarity match on the decision-record `problem` field, human-confirmed sample | Decision records + quarterly manual audit | Teams reword problem statements to avoid the flag. Audit a random sample manually every quarter |
| **Decision reversal rate** | Share of active decisions superseded within N days for reasons attributable to missing context at the time | `superseded_by` chains, with a mandatory reversal-reason code distinguishing *missing context* from *world changed* | Supersession lineage | The most gameable metric here: teams simply stop recording reversals, or reclassify every reversal as "world changed". Audit the reason codes; treat a falling reversal rate with a falling supersession-record rate as a **failure signal, not a success** |
| **Evidence coverage** | Share of synthesized claims carrying a citation to a retrievable evidence unit | Automated: parse response, verify every claim maps to a cited evidence ID (design principle P6) | Synthesis-node output validation | Citation padding — attaching loosely-relevant sources to inflate coverage. Sample-audit citation *relevance*, not just presence |
| **Adoption (A)** | Share of qualifying decisions where the Brain was consulted before approval | Query log joined to decision census by decision ID and time window | Query log + decision records | Mandating a query before approval produces 100% adoption and zero value. Measure *depth* (evidence opened, time in session) alongside breadth, and never make consultation a gate |
| **AI recommendation acceptance rate (ρ)** | Share of surfaced precedents/recommendations the user marks as used in the decision | Explicit in-product feedback plus behavioural signal (evidence opened, content carried into the decision record) | Session outcome events | Optimized by making recommendations trivially safe and obvious. **Track acceptance against decision materiality** — high acceptance concentrated in low-stakes decisions is a warning, not a win |

**Cross-cutting instrumentation rules.**

1. **Abstentions are logged as first-class events.** "I don't have enough evidence" is a correct
   outcome (per the agent design) and must appear in the denominator of every quality metric. A
   system that quietly drops abstentions will show excellent precision.
2. **No single metric is a target.** Every KPI above has a stated gaming path. Publish them as a
   panel, with the gaming counter-metric adjacent.
3. **Metrics that move in the wrong direction are reported anyway.** The panel is a measurement
   instrument, not a marketing dashboard.

---

## 7. Second-Order Value — real, and deliberately not quantified

These effects are, in our judgement, where the largest long-run value sits. We do not attach
numbers to them, because any number would be invented.

| Effect | Mechanism | Why we do not quantify it | Weak proxy (directional only) |
|---|---|---|---|
| **Onboarding ramp** | A new brand lead can retrieve precedent and rationale without a senior person as the interface. Gallup's ~12-month-to-peak figure (**FACT**, US) describes the mechanism's scale, not Think9's | `P_gap` in F7 is unmeasurable with acceptable precision; ramp is confounded by hire quality, role, and manager | Time-to-first-independent-decision by cohort, tracked over hiring cohorts |
| **Reduced key-person dependency** | Rationale externalized into records rather than resident in individuals. Walsh & Ungson (1991) frame organizational memory as distributed across retention facilities including *individuals* — turnover empties that bin with no residue (**INFERENCE**; journals.aom.org returned 403) | Requires a counterfactual departure to observe. Cannot be measured without someone leaving | Bus-factor audit: share of active decision records whose rationale is retrievable without contacting a specific named person |
| **Avoided repeated mistakes** | Rejected alternatives carry their rejection reason, so the next team does not re-run a failed path. AWS's ADR guidance notes rejected records are retained specifically *"to prevent future discussions on the same topic"* (**FACT**) | Counterfactual — you cannot count the experiments that were not run | Count of sessions where a user opened a rejected alternative and then did not pursue it; qualitative confirmation via interview |
| **Cross-brand transfer** | Szulanski (1996; 271 observations, 122 transfers, 8 companies) found the primary barriers to internal best-practice transfer were **absorptive capacity**, **causal ambiguity**, and an **arduous relationship** — not motivation (**FACT**) | The dependent variable (successful transfer) has no clean operational definition at Think9 yet | Count of ratified `GeneralizedLearning` records cited in a *different* brand's decision record, with the citing owner confirming influence |

**The Szulanski point is the strongest theoretical argument in the proposal and deserves stating
plainly.** Brand B does not fail to reuse Brand A's playbook because it is unwilling. It fails
because B cannot absorb it, nobody can articulate *why* it worked, and A and B have no working
channel. A system that fixes only *distribution* fixes none of the three. Capturing rationale
attacks causal ambiguity directly — that is the research justification for the decision-record
schema and for the context-difference panel.

Countervailing evidence we do not suppress: Argote, Beckman & Epple (1990) found that *"knowledge
acquired through production depreciates rapidly"* (**FACT**). Institutional memory is not a stock
that accumulates on its own. Second-order value therefore decays unless records are re-validated —
which is a recurring cost (`C_ratify`), not a one-time capture.

---

## 8. What We Cannot Promise

Stated in the proposal, not discovered afterwards.

1. **We cannot promise a percentage improvement in decision speed.** No credible figure exists
   until Think9 measures `f_i`, `R` and Δ. Anyone quoting one before the baseline is guessing.

2. **We cannot promise the value is large.** F1 bounds it: if Context Retrieval is a small share of
   cycle time, the ceiling is low. The baseline may reveal that Think9's bottleneck is stakeholder
   coordination or supplier lead time, in which case this system is the wrong investment and we
   would rather find that out in week six than in month eighteen.

3. **We cannot promise the finding transfers.** Judge & Miller's result holds *only in
   high-velocity environments*. Decision classes at Think9 that are not high-velocity should not be
   justified on speed grounds.

4. **We cannot promise causality from the cited research.** McKinsey's 1.98× and Bain's 6pp TSR are
   **associations across surveyed organizations**, not measured effects of deploying any system,
   and both come from self-reported survey instruments. They establish that the direction is
   plausible. They do not establish that Think9 Brain produces them.

5. **We cannot promise savings convert to cash.** Recovered hours are capacity. Cash requires an
   avoided hire or a demonstrated redeployment.

6. **We cannot promise quality improves.** The mechanisms (evidence coverage, contradiction
   flagging, temporal validity) are plausible quality supports, but decision quality is only
   knowable in hindsight and confounded by market outcomes. We propose measuring it; we do not
   forecast it.

7. **We cannot promise adoption.** `A` and `ρ` are behavioural, not technical, and they gate every
   value term in F3. See failure mode 3 in `11-risks-and-guardrails.md`.

8. **We cannot promise memory stays current.** Ratification is human labour. If `C_ratify` is not
   funded and owned, the records go stale and the measured Δ decays toward zero over the same
   period the costs continue.

9. **We cannot promise the extraction is accurate enough.** If decision-extraction precision is
   below the trust threshold, `ρ` collapses and no downstream value term survives. This is failure
   mode 1, and it is the one we consider most likely.

10. **We do not promise any of the figures we rejected.** No "2.5 hours per day searching", no "95%
    correlation", no "$5.7M per 1,000 workers", no "8 months to productivity". Each was traced to a
    broken or misattributed citation chain and is documented in `research/sources.md` §0. Their
    absence from this document is deliberate.

---

## 9. Reporting Cadence

| Horizon | What is reportable | What is not yet reportable |
|---|---|---|
| **Pre-build (weeks 0–6)** | D, R, `f_i` per decision class, `N_dup` from retrospective audit, `Δ_be` | Any Δ. Any value figure |
| **30 days post-crossover** | A, ρ, time-to-context, evidence coverage, abstention rate | Δ (novelty effect dominates), cycle time (insufficient closed decisions) |
| **90 days** | Provisional Δ for effort; repeated-question rate; `C_ratify` actuals | Quality, yield, reversal rate (too few completed lifecycles) |
| **180 days** | Headline Δ (difference-in-differences); F3, F9 populated; go/no-go against `Δ_be` | Long-run second-order effects |
| **12+ months** | Reversal rate, cross-brand transfer counts, onboarding ramp, outcome-backfill quality | — |

---

*Every research claim in this document traces to `research/sources.md`. Claims rejected during
verification are listed in that file's §0 and appear nowhere here. No Think9-specific figure in
this document is invented; every one is a named variable awaiting measurement.*
