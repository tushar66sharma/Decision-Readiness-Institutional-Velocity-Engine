# 01 — The Problem & The Opportunity

> **Track 3 — "Decision Velocity" & Institutional Memory**
> *"As brand portfolios grow, institutional knowledge gets fragmented and decision-making slows down."*

---

## 1. Think9's operating model, and where it breaks

```text
30+ Brands
     |
Multiple Teams  ──────────────► every brand runs its own experiments
     |
Multiple Functions  ──────────► sourcing, legal, growth, ops, product
     |
Thousands of Decisions  ──────► most made in meetings and Slack, not documents
     |
Rapid Experimentation  ───────► the decision rate is the point of the model
     |
Fragmented Knowledge  ────────► the reasoning lives in people, not systems
     |
Slow Context Reconstruction ──► ◄── THE BOTTLENECK
     |
Slower Decision Velocity
```

Building 30+ brands simultaneously is not thirty times harder than building one. It is
harder than that, and the reason is arithmetic rather than sentiment.

Brooks' coordination formula, `n(n−1)/2`, gives the number of pairwise communication paths
across n units. **At 30 brands that is 435 pairwise brand-to-brand paths.** *(Our arithmetic
applying Brooks' formula — not a cited finding.)* A shared centre operating 30 brands does
not face 30× the coordination load of operating one; it faces something closer to the
square. Every one of those paths is a channel along which a learning could travel and
usually doesn't.

This is the mechanism behind the industry's cautionary evidence. **Thrasio** raised over
$3B, was valued at $10B in 2021, and filed Chapter 11 in February 2024 — the aggregator
thesis was that a shared centre would produce synergies across many brands, and at scale
the synergies inverted into overhead. **Mensa Brands'** FY24 filings show the signature
pathology directly: **employee costs rose 35% year-on-year while advertising spend fell
38%** — coordination cost growing faster than the revenue-generating activity it exists to
support. Even **P&G**, the best multi-brand operator in the world, concluded under A.G.
Lafley that brand count past a threshold destroys focus, and shed ~100 brands to retain the
70–80 that produced ~90% of sales.

Think9 is proposing to run 30+ brands *simultaneously and from the ground up*. The
proposal below does not assume that is easy. It argues that it is survivable only if the
organization builds something none of those companies had: **a decision layer that makes
each brand's learning available to the other twenty-nine without adding a coordination
path.**

---

## 2. What actually goes wrong

These are the observable symptoms, each traceable to the same root cause.

| Symptom | What is actually happening |
|---|---|
| **Duplicated decisions** | Brand B researches from scratch a question Brand A closed six months ago. Nobody knew to ask. |
| **Repeated research** | The same supplier, the same claim, the same channel question — re-analysed because the prior analysis is unfindable *as an analysis*. |
| **Lost context** | The decision survives in a document. The *reasoning* does not. Six months later nobody can say why the cheaper supplier was chosen. |
| **Slow onboarding** | A new joiner's only route to precedent is a senior person's memory. Gallup's own figure is ~**12 months** to peak performance. |
| **Key-person dependency** | Institutional memory is resident in a handful of people. Their calendar becomes the organization's rate limiter. |
| **Repeated mistakes** | An assumption fails, the decision is reversed, and the *lesson* is never recorded in a form a different brand can retrieve. |
| **Inconsistent execution** | Two brands apply two different standards because one is working from a policy that was superseded. |
| **Slow approvals** | The approver spends the meeting reconstructing context that should have arrived with the request. |
| **Scattered information** | Drive, Slack, Notion, transcripts, spreadsheets. Each is searchable; the *decision* spans all of them. |
| **Learnings don't transfer** | The hardest one — and the research says it is not a motivation problem. See §5. |

---

## 3. The insight: the bottleneck is context reconstruction, not information access

This is the central claim of the proposal, and it is deliberately contrarian.

The obvious diagnosis is *"we can't find things."* If that were the whole problem, the
right answer would be to buy an enterprise search product and stop — and we say so plainly
in the build-vs-buy analysis. Glean and Microsoft 365 Copilot are genuinely good at
retrieval, permissions, and connectors, and Think9 should not build any of that.

But watch what actually happens when someone asks an operational question:

> *"Can we launch this product with this claim?"*

Answering it requires assembling: previous brand decisions, current legal guidance,
regulatory constraints, prior launch outcomes, consumer research, prior experiments,
supplier information, leadership discussion, and historical meeting notes. Search returns
**ten documents**. The employee then spends two hours doing the actual work — reading them,
sequencing them in time, working out which are still authoritative, inferring the reasoning
that was never written down, and finding the person who remembers the rest.

**That reconstruction is the bottleneck.** Better search makes step one faster. It does not
touch steps two through five.

### Why this is structural, not a tooling gap

A decision is not a document. A decision is a **temporal object** composed of:

- the **problem** it answered
- the **choice** made
- the **rationale** — why
- the **alternatives** rejected, and *why they were rejected*
- the **assumptions** it rested on
- the **evidence** that supported it
- the **people** accountable
- an **outcome** that only becomes knowable months later
- a **validity period**, because it may since have been superseded

Almost none of that structure exists in the source material. A Slack thread contains
fragments of it. A meeting note contains more. Neither contains it *as a queryable object*.
So no improvement in document retrieval can produce it — **the structure must be
constructed, ratified by a human, and maintained over time.** That is what makes this an
agentic systems problem rather than a search problem.

### The moment, in Think9's own data

The seeded prototype corpus contains a Slack thread from August 2025. The last message,
after a supplier failure caused a 12-day stockout, reads:

> *"also can we note somewhere that we took the Meridian decision on unit cost. we saved
> ~12% per kg and it has now cost us a stockout and a deferred serum launch. I don't want us
> to forget that when the next supplier decision comes up."*

That is institutional memory being requested, out loud, and not existing. Six months later
a different brand made a supplier decision. Whether that lesson reached them was, in the
current state of the world, a matter of luck about who happened to be in both rooms.

---

## 4. Why speed and rigour are not in tension

The reflexive objection to any "decision velocity" system is that it trades quality for
speed. The evidence says the opposite.

- **McKinsey (n=1,259):** respondents reporting *fast* decision-making were **1.98× more
  likely** to also report *high-quality* decisions. Speed and quality are complements.
- **Eisenhardt (1989)**, studying eight firms in a high-velocity industry, found fast
  decision-makers used **more** information and generated **more** alternatives than slow
  ones. What distinguished them was **real-time** information availability, not less
  analysis.
- **Bain (~800 companies):** top-quintile decision performers show total shareholder returns
  roughly **6 percentage points** higher.

The mechanism matters: slowness does not buy rigour. It buys latency. What fast
organizations have is context *already assembled* when the decision arrives — which is
precisely the functional specification for Think9 Brain.

**One honest boundary condition.** Judge & Miller (1991) found decision speed improved
performance **only in high-velocity environments**. India's D2C consumer market qualifies.
We state the condition rather than hiding it.

> **A note on evidence.** The widely-repeated claim that knowledge workers spend "2.5 hours
> a day searching for information" appears in most decks on this topic. We traced it: IDC's
> 2001 paper cited a 1998 presentation that does not contain the claim, and IDC's own later
> studies found ~8.8 hours *per week*. We do not use it. The same applies to "Bain found a
> 95% correlation" (Bain said 95% *confidence level*) and four other common statistics —
> all documented in `research/sources.md §0`. **We would rather present a measurement model
> Think9 populates from its own baseline than a borrowed number that does not survive
> scrutiny.**

---

## 5. Why knowledge doesn't move between brands — and it isn't unwillingness

The most important research finding for a 30-brand portfolio is counter-intuitive.

**Szulanski (1996)** studied **271 observations of 122 best-practice transfers across 8
companies**. The prevailing assumption was that the barrier is motivational — people hoard,
or can't be bothered to share. It isn't. The dominant impediments were:

1. **The recipient's lack of absorptive capacity** — Brand B lacks the base to use it
2. **Causal ambiguity** — *nobody can articulate why it worked*
3. **An arduous relationship** between source and recipient

This reframes the entire design. A system that only fixes *distribution* — that makes Brand
A's documents findable by Brand B — addresses none of the three. **Capturing rationale
attacks causal ambiguity directly**, which is why the decision record's `rationale` and
`why_rejected` fields are the highest-value part of the schema, and why cross-brand
precedent must ship with an explicit statement of the conditions under which it held.

Two further findings complete the picture:

- **Walsh & Ungson (1991)** established that organizational memory is *not centrally
  stored* — it is distributed across retention facilities including individuals, culture,
  **transformations** (the decision logic itself), structures, and external archives. **A
  document repository captures one of these.** The decision logic lives in the
  "transformations" bin, which is exactly what a Brain must externalize — and exactly what
  turnover empties with no residue.
- **Argote, Beckman & Epple (1990)** found that knowledge acquired through doing
  *"depreciates rapidly."* Institutional memory is not a stock that accumulates
  automatically. It decays unless actively re-encoded — which is why our schema carries
  assumption-validity and review dates rather than treating records as permanent truth.

---

## 6. Why previous knowledge-management efforts failed, and what that demands

Any proposal in this space has to answer why it won't become the next unused wiki.

**Chua & Lam (2005)** analysed documented KM project failures and found causes distributed
across **four types: technology, culture, content, and project management.** Technology is
one of four. Most AI knowledge products address only that one.

**Snowden (2002)** goes further: *"We are reaching the end of the second generation of
knowledge management, with its focus on tacit-explicit knowledge conversion."* You cannot
fully externalize tacit knowledge. A system that promises total capture will fail.

Three design consequences we commit to:

1. **Contribution must be a byproduct, not an act of altruism.** Records are proposed by
   agents from artifacts people already produce. A human ratifies in seconds, not minutes.
2. **Route to a person, never a queue.** Unowned queues are where records go to die.
3. **The system must also route people to people.** Wegner's transactive-memory work — and
   the experimental confirmation by Liang, Moreland & Argote (1995) — says the directory
   layer ("who has already solved this") is as valuable as the content layer. In a
   multi-brand house the expensive failure is not that the answer doesn't exist; it's that
   Brand 17 doesn't know Brand 4 already has it.

---

## 7. The opportunity

If context reconstruction is the bottleneck, the opportunity is not "faster search." It is
**a decision layer that turns 30 brands from 30 parallel learning curves into one
compounding one.**

Concretely, Think9 Brain makes possible:

- **Precedent on demand.** *"Have we solved this before?"* returns a reconstructed decision
  with rationale, rejected alternatives, and what actually happened — not ten documents.
- **Temporal correctness.** *"Is this still valid?"* — a question no document-search product
  answers, because documents have no notion of authority over time.
- **Cross-brand transfer with the context attached.** Brand A's learning reaches Brand B as
  a pattern plus the conditions under which it held, and an explicit statement of how the
  two situations differ. This directly attacks Szulanski's causal ambiguity.
- **Onboarding that doesn't route through a senior person's calendar.** A new joiner asks
  the organization instead of asking a colleague.
- **Mistakes that are made once.** A failed assumption becomes a retrievable object rather
  than a story two people remember.

### What we are not promising

No invented percentage improvements appear anywhere in this proposal. `10-business-impact.md`
supplies **formulas with named variables** and a **baseline measurement protocol** — how
Think9 measures its own current state *before* building, so that improvement is provable
rather than asserted. That is a deliberate choice: a decision-intelligence system that
launches with fabricated metrics has failed its own thesis on day one.

---

## 8. Why this requires an agentic system

Stating this precisely, because "use AI" is not an architecture.

| Requirement | Why deterministic software cannot do it | Why a single LLM call cannot either |
|---|---|---|
| Turn a Slack thread into a decision record | Requires reading intent from informal prose | Needs retrieval, entity resolution, and a ratification workflow |
| Reconstruct a decision spanning 6 documents over 18 months | Requires judgment about relevance and sequencing | Exceeds a single context window and needs permission-scoped retrieval |
| Detect that a decision rests on a superseded policy | Candidate detection *is* deterministic — assessment is not | Requires graph traversal plus temporal logic plus semantic judgment |
| Generalize a brand learning without leaking brand specifics | Abstraction requires judgment | Requires a human ratification gate the model cannot provide itself |

But note what *is* deterministic, because getting this boundary wrong is the most common
failure in AI architecture proposals: **permission filtering, temporal validity resolution,
supersession-chain traversal, rank fusion, citation linkage, and audit logging are all
deterministic code.** Using an LLM for work that deterministic code does correctly adds
latency, cost, and nondeterminism while removing testability. The full boundary is specified
in `03-system-architecture.md`.

---

**Next:** [`02-think9-brain.md`](02-think9-brain.md) — what the system is, who uses it, and
what it must never do.
