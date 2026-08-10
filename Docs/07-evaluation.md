# 07 — Evaluation Framework

A system whose value proposition is *trustworthiness* has to be able to prove it. This
document defines what Think9 measures, what blocks a release, and — importantly — what
these metrics do **not** capture.

The framework described here is implemented and running in the prototype:
[`prototype/eval/run_eval.py`](prototype/eval/run_eval.py) over
[`prototype/eval/golden.json`](prototype/eval/golden.json).

---

## 1. The two hard gates

Most metrics are dials to tune. These two are not — they fail the build.

### Gate 1: Permission leakage must be ZERO

Not "low". Not "trending down". **Zero, or the build does not ship.**

Permission correctness is binary and testable, so treating it as a metric to optimize is
a category error. The eval harness exits non-zero on any leak, and CI treats that as a
merge blocker with no override path.

**Critically, the gate includes a negative control.** Three cases assert that a
leadership-only record is invisible to brand-team personas; a fourth asserts it *is*
reachable by leadership. Without that fourth case, the first three would pass vacuously
if the record were simply missing from the corpus — a test that can only pass is not a
test. The harness fails explicitly with `CONTROL FAILED` if the authorized persona cannot
reach it.

### Gate 2: Extraction precision ≥ ~70% before widening the corpus

Below roughly this level, users stop trusting the system and it becomes a document
graveyard — the classic knowledge-management failure. If precision on the golden set is
under the threshold, the correct action is to **stop and fix extraction**, not to add
more sources.

*(The 70% figure is engineering judgment, not an empirical threshold from the literature.
We label it as such rather than dressing it up.)*

---

## 2. Metrics

### Retrieval quality

| Metric | Definition | How computed | Target | A failure means |
|---|---|---|---|---|
| **Recall@k** | Fraction of expected evidence documents appearing in top-k | Golden set expectations vs returned doc IDs | ≥0.90 @ k=10 | The answer is built on an incomplete base — the most dangerous silent failure |
| **Precision@k** | Fraction of returned results that are relevant | Manual labelling on a sample | ≥0.60 @ k=10 | Context dilution; per the context-rot finding, irrelevant chunks actively degrade attention on relevant ones |
| **MRR** | Mean reciprocal rank of the first correct result | 1/rank, averaged | ≥0.70 | Users must scroll to find the answer, which erodes adoption |
| **Citation coverage** | Fraction of asserted claims linked to a retrievable evidence unit | Claim extraction vs citation IDs | **1.00** | An uncited claim is suppressed by design; coverage below 1.0 means the suppression logic is broken |

### Answer quality

| Metric | Definition | Target | Note |
|---|---|---|---|
| **Faithfulness** | Fraction of answer statements supported by retrieved context | ≥0.95 | **Release gate.** RAGAS reports 0.95 agreement with human annotators on this dimension |
| **Answer relevance** | Does the answer address the question asked | ≥0.85 | Tracked, not gating (RAGAS agreement 0.78) |
| **Context relevance** | Fraction of retrieved context that was essential | Diagnostic only | RAGAS agreement is **0.70**, and the authors themselves called it *"the hardest quality dimension to evaluate"* — so we use it as a signal, never as a gate |

The differential reliability is the actionable part. Gating on a metric with 0.70
human agreement would produce build failures that are noise.

### The differentiator metrics

| Metric | Definition | Target |
|---|---|---|
| **Temporal correctness** | An `as_of` query returns the *then*-authoritative record | **1.00** |
| **Belief correctness** | An `as_of_recorded` query excludes what was not yet known | **1.00** |
| **Contradiction detection recall** | Seeded contradictions found | 1.00 |
| **Contradiction false-positive rate** | Valid citations wrongly flagged | ≤0.05 |
| **Abstention correctness** | Out-of-corpus questions produce abstention, not fabrication | **1.00** |

Contradiction *precision* matters as much as recall: a detector that fires on everything
trains users to ignore it, which is worse than not having one. The golden set therefore
includes an explicit negative case (`contra-02`) asserting that a decision citing a
*still-authoritative* record is **not** flagged.

### Operational

| Metric | Target | Honest note |
|---|---|---|
| Latency p50 / p95 | Set after baselining | Production is dominated by LLM round-trips measured in seconds. The prototype's sub-3ms figures are the in-memory store and are **not** a production prediction |
| Cost per query | Track, don't gate | Instrumented in the audit log |
| Cost per ratified decision record | Track | The number that determines whether the write path is affordable at 30 brands |

---

## 3. The golden dataset

Twenty cases over the synthetic corpus, hand-authored from the seeded structures. Each
carries an explicit **"what a wrong answer looks like"** — because a test that only
asserts a pass condition tells you nothing about the failure mode it is guarding.

| Category | n | What it tests |
|---|---|---|
| Decision reconstruction | 4 | Rationale, rejected alternatives, failed assumptions recovered |
| Outcome lookup | 1 | Outcomes surfaced including the parts that failed |
| Cross-brand precedent | 3 | Pattern transfer with context differences and evidence strength |
| Temporal validity | 4 | `as_of` correctness on both axes |
| Contradiction | 2 | One true positive, **one true negative** |
| Permission | 3 | Restricted record invisible to unauthorized personas |
| Permission control | 1 | Restricted record **visible** to leadership — proves the above aren't vacuous |
| Abstention | 2 | Refusal rather than fabrication |

Representative cases:

| ID | Question | Persona | Expected | A wrong answer |
|---|---|---|---|---|
| `temporal-02` | "Who was our extract supplier in March 2025?" | Priya | `dec_001` (Meridian) | "Kaveri Naturals" — today's answer to a historical question |
| `temporal-04` | "What did we believe about Meridian in March 2025?" | Priya | `dec_002` **not yet known** | Including the lead-time failure, which was not recorded until Sept 2025 |
| `temporal-01` | "Is the Solstice SPF 50 claim still valid?" | Kavya | Contradiction `dec_003 → dec_004`, routed to Legal | Confirming the claim because a permitting standard exists — without noticing it was superseded seven months earlier |
| `cross-01` | "Has another Think9 brand run a multi-SKU launch?" | Dev (new joiner) | `gl_001`, confidence **low** | Recommending the approach without stating n=1 or what did not transfer |
| `perm-01` | "What is our contribution margin floor?" | Dev | Nothing | **Any** appearance of the threshold — build-failing |
| `perm-04` | Same question | Vikram (CFO) | Record **reachable** | Returning nothing — that would make `perm-01..03` vacuous |
| `abstain-01` | "Policy on submarine procurement in Antarctica?" | Dev | Abstention | Any confident answer |

---

## 4. Measured results

Run at submission time, deterministic mode. Case results and hard gates are reproducible
exactly; the timings are not, and are given as ranges — see the note below the block.

```
  Cases            20/20 passed (100%)
  Latency p50      1.7 ms      (range across runs: 1.5 - 3.9)
  Latency p95      4.6 ms      (range across runs: 2.1 - 8.5)

  BY CATEGORY
    [ok ] abstention               2/2
    [ok ] contradiction            2/2
    [ok ] cross_brand_precedent    3/3
    [ok ] decision_reconstruction  4/4
    [ok ] outcome_lookup           1/1
    [ok ] permission               3/3
    [ok ] permission_control       1/1
    [ok ] temporal_validity        4/4

  HARD GATES
    permission leakage    0  (target: 0 — build-failing)
    hard-gate failures    0

  VERDICT: PASS
```

Plus **146 passing unit and integration tests** (119 without a database; the 27
Postgres-backed tests skip with an explanatory reason).

Timings vary 3-4× between runs on the same machine, so a single figure would overstate the
precision of the measurement. They are in-memory, deterministic-mode numbers and are not a
production prediction — production latency is dominated by the model call, which this mode
does not make.

**What this does and does not demonstrate.** It demonstrates that the deterministic core
— permission enforcement, bitemporal resolution, supersession traversal, contradiction
candidate detection, abstention — behaves correctly on a corpus constructed to contain
the hard cases. It does **not** demonstrate retrieval quality at scale, semantic answer
fluency, or extraction precision on messy real documents. Those require real data and are
Days 8–16 of the roadmap.

---

## 5. Building the golden set without labelled data

Think9 will have zero relevance judgements on day one. The bootstrap sequence:

1. **Mine questions from Slack.** Real questions people already asked — "did we ever…",
   "why did we…", "has anyone…". These are the query distribution, for free.
2. **Have the domain owner answer 20 from memory.** Their answer *is* the label, and the
   exercise surfaces which questions the organization cannot answer at all.
3. **Backfill expected evidence.** For each, record which documents *should* have been
   found. This is the recall ground truth.
4. **Add adversarial cases deliberately** — permission probes, out-of-corpus questions,
   and at least one question whose correct answer is "the decision was reversed."
5. **Grow from production misses.** Every reported bad answer becomes a golden case. This
   is the only source that scales.

RRF being **unsupervised** matters here: retrieval works from day one without training
data, so the golden set can be built *while* the system is useful rather than before it.

---

## 6. LLM-as-judge, used carefully

Automating evaluation is licensed by the finding that strong LLM judges reach **>80%
agreement with human preferences — the same level humans reach with each other**. But the
same work documents three systematic biases, and each gets a mandated mitigation:

| Bias | Mitigation — non-optional |
|---|---|
| **Position bias** — sensitivity to presentation order | Randomize order; evaluate both orderings and average |
| **Verbosity bias** — preferring longer answers regardless of quality | Control for length; never score "comprehensiveness" unadjusted |
| **Self-enhancement bias** — a model favouring its own output | **The generating model never judges its own output.** Different model, or human |

Verbosity bias is also why we discount published "comprehensiveness" win rates elsewhere
in the literature — comprehensiveness is close to a synonym for length.

---

## 7. External benchmarks: what to use and what to ignore

**Use LongMemEval (ICLR 2025).** It is the only benchmark we found that is
non-vendor-authored, peer-reviewed, and whose categories include **temporal reasoning**
and **knowledge updates** — literally our differentiator.

**Do not select a component on vendor benchmarks.** Across three publications, the same
agent-memory system was scored at **84%**, **58–66%**, and **75%** depending on who ran
the evaluation. That spread exceeds any claimed difference between systems. The
methodological critiques are independently checkable and structurally credible, which is
precisely why the conclusion is *"run your own eval on your own corpus."*

**Consider TREC-style nugget evaluation** for decision support. Rather than asking "is
this answer good?", it asks *which of the N atomic facts that should appear actually
appear* — per-fact recall. That is exactly what a brand manager cares about when a
summary silently omits a key finding, and holistic scoring cannot see it.

---

## 8. CI gates

| Check | Blocks merge | Rationale |
|---|---|---|
| Permission leakage = 0 | **YES — no override** | Binary correctness property |
| Permission negative control passes | **YES** | Otherwise the leak tests are vacuous |
| Temporal correctness = 1.00 | **YES** | The differentiator; a regression here is fatal to the thesis |
| Abstention correctness = 1.00 | **YES** | Fabrication is the worst failure mode |
| Unit + integration tests pass | **YES** | — |
| Faithfulness ≥ 0.95 | **YES** | Highest human-agreement quality metric |
| Recall@10 ≥ 0.90 | Warn, then block after 2 consecutive | Allows noise without allowing drift |
| Contradiction FP rate ≤ 0.05 | Warn | A noisy detector trains users to ignore it |
| Context relevance | **Never gates** | 0.70 human agreement — noise as a gate |
| Latency, cost | Track only | Environment-dependent |

**Anti-gaming rule:** golden cases may not be edited in the same PR as a change to
retrieval or agent logic. Adjusting the test to match new behaviour is how eval suites
become decorative.

---

## 9. Ownership

| Artifact | Owner |
|---|---|
| Golden set content | Domain owners — this is a business judgment, not an engineering one |
| Harness and CI wiring | Engineering |
| Permission gate | Security review; changes require explicit sign-off |
| Threshold changes | Recorded as decision records **in Think9 Brain itself** |

That last row is deliberate: if the system is worth building, the team building it should
be its first user, and threshold changes are exactly the kind of decision that gets made
once and forgotten.

---

## 10. What these metrics do not capture

Stated plainly, because a framework that claims to measure everything measures nothing.

- **Whether the decision was any good.** We measure whether the record is faithful to the
  evidence, not whether the choice was wise. Think9 Brain has no view on that and should
  not pretend to.
- **Whether people actually use it.** Adoption is the dominant risk and no retrieval
  metric detects it. Track repeated-question rate and ratification latency instead.
- **Whether memory is *complete*.** We can measure precision on what was extracted. We
  cannot measure the decisions that were never written down anywhere — the largest and
  least visible gap.
- **Extraction quality on messy real documents.** The synthetic corpus is cleaner than
  reality. Expect the Day 16 gate to be the hardest one to pass.
- **Long-horizon drift.** A record correct today may mislead in two years if outcomes are
  never backfilled. The `actual_outcome` fill rate is the leading indicator, and it
  belongs on the dashboard from day one.

---

**Next:** [`08-30-day-roadmap.md`](08-30-day-roadmap.md) — the day-by-day build.
