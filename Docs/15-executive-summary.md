# 15 — Executive Summary

*Written for a non-technical reader. No prior knowledge of AI systems assumed.*

---

## 1. The problem

Think9 is building 30+ brands at once. Every one of them makes decisions every week —
which supplier to contract, whether a claim can go on pack, how to sequence a launch.
Those decisions get made in meetings and Slack threads.

The decision survives. **The reasoning doesn't.**

Six months later, someone asks *"why did we choose this supplier?"* and the honest answer
is that nobody knows without finding the two or three people who were in the room. If
they've moved on, the answer is gone.

---

## 2. Why it matters at 30 brands

At one brand, this is an inconvenience — you ask the person next to you.

At 30 brands, it compounds. Coordination paths between brands grow roughly with the
*square* of brand count: 30 brands means **435 possible brand-to-brand connections**
*(our arithmetic)*. Each one is a route a lesson could travel and usually doesn't. So:

- Two brands independently research the same supplier question
- A brand repeats an experiment another brand already abandoned
- A policy changes and a brand keeps operating on the old one
- A new joiner's only route to precedent is a senior person's calendar

The industry evidence is worth taking seriously. **Thrasio** — built on exactly the thesis
that a shared centre creates synergies across many brands — raised over $3 billion and
filed for **Chapter 11 in February 2024**. **Mensa Brands'** last filed year shows employee
costs up 35% while advertising spend fell 38%: coordination cost growing faster than the
business it supports.

Running 30+ brands is survivable only with something those companies didn't have.

---

## 3. The key insight

The obvious diagnosis is *"we can't find things."* If that were true, the right answer
would be to buy a search product and stop — **and we say so plainly in this proposal.**

But watch what actually happens. Search returns ten documents in two seconds. The employee
then spends **two hours** doing the real work: putting those documents in time order,
working out which are still current, inferring reasoning nobody wrote down, and tracking
down whoever remembers the rest.

> **The bottleneck isn't finding information. It's reconstructing the context needed to
> decide.**

And that can't be fixed by better search, because **a decision is not a document.** A
decision is:

- the problem being solved
- the choice made, and *why*
- **the alternatives rejected, and why they were rejected**
- the assumptions it rested on
- who was accountable
- how long it stayed valid
- **what actually happened afterwards** — which is only knowable months later

Almost none of that is written down anywhere. It has to be *constructed*.

---

## 4. The solution

**Think9 Brain** reads what Think9 already produces — meeting notes, Slack threads,
transcripts, legal playbooks — and builds a structured record of what was decided and why.
A named person confirms each record. Then anyone can ask a question in plain English and
get the decision back, with its reasoning and its sources.

Ask *"why did we stop using that supplier?"* and instead of ten documents you get:

> **Decision:** discontinued, moved to the alternative supplier, October 2025
> **Why:** delivered lead time drifted from a quoted 21 days to 45, causing a 12-day
> stockout and a two-month launch delay — which cost more than the 12% price saving that
> drove the original choice
> **Alternatives rejected:** three, each with the reason
> **The assumption that failed:** "lead time will hold near 21 days"
> **What happened next:** lead time has averaged 26 days since; no stockouts
> **Also relevant:** another brand applied this same lesson four months later

---

## 5. How it works

Four things happen that a search tool doesn't do:

**It knows *when* things were true.** Every record carries two dates: when it governed the
business, and when Think9 learned it. So *"who was our supplier in March 2025?"* returns a
different — and correct — answer from *"who is it now?"* This is the single most
distinctive capability, and no document-search product has it.

**It knows when a decision has been overtaken.** In the working prototype, a pack claim
approved in January 2026 is flagged because it relies on a legal standard that was replaced
**seven months earlier**. Nobody noticed at the time. The system notices — and routes it to
Legal rather than deciding the matter itself.

**It moves lessons between brands without moving confidential data.** One brand's decision
never reaches another. A de-identified *pattern* does — together with an explicit statement
of how the two situations differ, and what *didn't* transfer. A system that says "they did
X, so do X" would be actively harmful.

**A person always confirms.** The AI drafts; a named human accepts, edits or rejects. The
AI is never the author of record.

---

## 6. Why this needs AI, specifically

Three of these steps genuinely require judgment that ordinary software can't provide:
reading intent out of an informal Slack thread, assembling a decision that spans six
documents over eighteen months, and abstracting one brand's lesson into a pattern.

Equally important — and this is where many AI proposals go wrong — **most of the system is
deliberately not AI.** Checking who's allowed to see what, working out which record is
current, tracing what replaced what, linking claims to sources: all of that is ordinary,
testable code. Using AI where plain logic works adds cost, slowness and unpredictability
while removing the ability to prove it's right.

---

## 7. Architecture, in one line

Sources → permission-aware ingestion → AI drafts decision records → **a person confirms** →
structured memory → question-answering → decision card with sources.

Built as a single deployable system rather than a dozen moving parts, because it doesn't
have users yet and complexity should be earned.

---

## 8. The prototype

A working prototype is included. It runs offline with no API key.

```
146 automated tests passing
20/20 evaluation cases passing
Zero permission leaks
```

The permission result carries a detail worth understanding: the tests confirm a
leadership-only document is invisible to brand teams **and** that leadership *can* see it.
Without that second check, the first would pass even if the document simply didn't exist —
a test that can only pass isn't a test.

We also found and fixed **thirteen** real bugs during testing, and they're documented rather
than quietly repaired. A prototype where nothing went wrong usually means nothing was
checked.

The most instructive one arrived last. The system can store its data two ways — a simple
in-memory version and the real production database — and we made the two answer the same
questions and compared them. They disagreed. The cause was that on the database side, the
keyword half of the search was matching *nothing at all*: it was silently requiring every
word of a question to appear in the same paragraph. Every existing check had passed,
because each one asked "did we get a sensible answer?" and the other half of the search was
quietly covering for the dead half. **Two independent implementations checking each other
found what neither found alone** — which is the same argument this proposal makes for why a
human ratifies every decision record.

**Now verified:** the production database configuration was unexecuted in an earlier draft
and has since been run end to end against PostgreSQL 18.4. The places that said otherwise
were updated rather than left standing.

---

## 9. Business impact — and what we won't claim

**This proposal contains no invented numbers.** No "40% faster decisions." No projected
rupee savings. That's deliberate: a system built to make the organization more rigorous
cannot launch on figures it made up.

Instead we supply a **measurement model** Think9 fills from its own baseline:

```
Hours saved per year = D × R × Δ
   D = decisions per year needing precedent research   → measure
   R = average research hours per decision             → measure
   Δ = reduction achieved                              → MEASURE, don't assume
```

*(`10-business-impact.md` carries the full version, which also accounts for how many
people actually adopt it and how often it returns a usable answer — both of which reduce
the realistic figure. The simplified form above is the shape of the argument; the fuller
one is what Think9 should actually populate.)*

Plus a protocol for measuring D and R *before* building, so improvement is provable rather
than asserted, and a pre-committed threshold below which the project should be stopped.

What the evidence does support:

- Organizations that decide **fast** are **1.98× more likely** to also report deciding
  **well** (McKinsey, n=1,259). Speed and rigour are complements, not a trade-off.
- Top-quintile decision performers show shareholder returns roughly **6 percentage points**
  higher (Bain, ~800 companies).
- The reason lessons don't move between business units is **not** unwillingness. Research
  covering 271 transfers across 8 companies found the real barriers are that the receiving
  team can't absorb it, **nobody can explain why it worked**, and the two teams have no
  working relationship. Capturing the *why* attacks the main barrier directly.

We also **excluded** several famous statistics after tracing them to broken sources —
including the widely-quoted "knowledge workers spend 2.5 hours a day searching," which
traces back to a 1998 presentation that doesn't contain the claim.

---

## 10. Risks

**The three ways this realistically fails:**

1. **The AI's drafts aren't accurate enough to trust.** Below roughly 70% accuracy, people
   stop believing it and it becomes another ignored system. *Mitigation:* a hard checkpoint
   at Day 16 — if accuracy is below the bar, stop and fix it rather than adding more data.
2. **Nobody confirms the records, so the memory goes stale.** This is what killed most
   corporate knowledge systems. *Mitigation:* confirmation must take seconds, not minutes,
   and must go to a named person rather than a shared queue.
3. **Not enough people use it.** No technical measure detects this.

**Two security points stated honestly.** First, this kind of system doesn't create
permission problems — it *exposes* existing ones, because content that was previously safe
by being hard to find becomes easy to find. Microsoft's own guidance for its equivalent
product leads with fixing this. A permission clean-up must happen **before** launch.

Second, the class of attack where hidden instructions are planted in documents the AI reads
is **not a solved problem** industry-wide. We contain the damage rather than claiming
immunity, and the proposal says so.

---

## 11. The 30-day MVP

| Days | What happens |
|---|---|
| 1–3 | Validate the problem, agree success measures, **audit permissions before touching any data** |
| 4–7 | Decision record design, first data loaded |
| 8–14 | Search and memory working |
| 15–21 | AI reasoning, time-awareness, contradiction detection, approval flow |
| 22–26 | The interface |
| 27–30 | Testing, security, deployment, demo |

30 days produces a **measurable working system on a narrow slice** — not a finished
platform for 30 brands. The roadmap says exactly which nine things would still be missing.

---

## 12. Next steps

1. **Run the cheap test first.** Before building anything, put a decision template in a
   shared document for one function and see whether anyone maintains it for a month. If
   people won't spend thirty seconds confirming a record, no technology fixes that — and
   Think9 learns it for the price of an afternoon.
2. **Audit permissions.** Before ingestion, not after.
3. **Check the legal basis with counsel** for processing employee messages and transcripts.
   This is the single biggest question that could change feasibility.
4. **Measure the baseline** — how many decisions need precedent research, and how long that
   research takes today.
5. **Pick three areas** — sourcing, claims, launch strategy — and prove it there first.
6. **Then run the 30 days.**

---

### One honest note on build-versus-buy

If Think9's problem is simply that people can't find documents, the right answer is to buy
an existing search product and stop. Those products are good, and this proposal recommends
buying rather than building that layer.

Products that model decisions also already exist — Cloverpop and Aera both do. But they
require someone to run *their* process for a decision to be captured. **Think9's decisions
have already happened, informally, and nobody is going to go back and fill in a form.**

The gap worth building into is the combination of four things, which we could not find in
any single product: decisions **derived from what people already write**, **awareness of
when things stopped being true**, **respecting existing access permissions**, and
**transferring lessons between brands**. That combination is roughly a quarter of the
system — and all of the defensibility.
