# 11 — Risks and Guardrails

**Purpose.** This is the section a reviewer should read first if they want to know whether the
proposal is serious. It states what can go wrong, how likely we think it is, how we would detect it,
and what we do once it has already happened.

**On the probability column.** Probabilities are our engineering judgement on a three-point scale
(**High** / **Medium** / **Low**), not measured frequencies. We have no incident base rate for a
system that does not yet exist, and inventing one would be exactly the behaviour this proposal
argues against. They are stated as judgement so a reviewer can disagree with them specifically.

**On impact.** **Critical** = irreversible harm or a compliance breach. **High** = a wrong business
decision, or loss of user trust that is hard to recover. **Medium** = degraded usefulness. **Low** =
annoyance.

Labels: **FACT** (primary source read), **INFERENCE**, **VENDOR-REPORTED**, **OURS**.

---

## 1. Risk Register — Correctness and Memory Integrity

| Risk | Impact | Probability | Mitigation | Detection | Recovery |
|---|---|---|---|---|---|
| **Hallucination** — model asserts a decision, rationale, or participant that does not exist | High | **High** (it is the base behaviour of the technology; the question is containment, not elimination) | Citation-constrained synthesis: uncited assertions are *suppressed*, not shown with a disclaimer (P6). Deterministic ID mapping for citations so links cannot be invented. Evidence floor below which the node abstains. Abstention is a first-class, non-penalized outcome | Automated faithfulness scoring per Ragas `F = |V|/|S|`; agreement with human annotators reported at **0.95 for faithfulness** (**FACT**, EACL 2024) — high enough to gate releases. Every response validated against its cited evidence IDs pre-render. In-product "this is wrong" flag routed to a triage queue | Suppress the response class; roll back the synthesis prompt/model version; re-run the golden eval set. Every flagged answer becomes a permanent regression test case |
| **Wrong historical reconstruction** — the decision is real, but the assembled rationale, alternatives or participants are wrong | High | **Medium** | Human ratification before any record reaches `active` (P2). Extraction confidence recorded on the record and surfaced in the UI. Reconstruction shows source excerpts inline, not just a synthesized narrative | Sampled human audit of ratified records against source artifacts. Disagreement rate between ratifier and extractor tracked as a first-class metric. Participants named in a record can contest it | Mark `disputed`; the record is withheld from retrieval while disputed. Write a corrected record that `supersedes` the wrong one — never edit in place. Journal the correction |
| **Superseded decision surfaced as current** | High | **Medium** | Temporal validation is a deterministic node that is never skipped; supersession resolved in the query predicate, not by the model. `as_of` semantics distinguish "what was authoritative then" from "now". Targets PG18 `WITHOUT OVERLAPS` so non-overlapping authority is a *database constraint*, not application logic (**FACT** — PG18 release notes) | Temporal-correctness suite in the golden eval: does an `as_of` query return the then-authoritative record? Alert on any active record whose valid interval overlaps another for the same scope | Deterministic fix — repair the supersession edge and the answer changes immediately for everyone. Re-run affected queries from the audit log and notify users who received the stale answer |
| **Conflicting information across sources** | Medium | **High** | Deterministic candidate detection (same entity, overlapping validity, differing outcome) narrows the set; LLM only *assesses* whether a candidate pair genuinely conflicts. The model is **never** handed both records and left to choose — this is textbook inter-context conflict, which LLMs handle unreliably (**FACT** — *Knowledge Conflicts for LLMs*, EMNLP 2024) | Contradiction-detection rate in the eval set; count of open unresolved conflicts as a standing health metric | Surface the conflict explicitly to the user with both records and their provenance; route to the accountable owner for adjudication. Never silently pick a winner |
| **Incorrect institutional memory becomes authoritative** — a wrong record is ratified, cited repeatedly, and hardens into fact | **Critical** | **Medium** | Named accountable ratifier per record (not a committee). Immutable journal of who ratified what and when. Rationale-capture makes the reasoning inspectable rather than a bare assertion. Periodic re-validation of assumptions with `still_holds` / `last_checked` fields | Citation-frequency monitoring: records cited above a threshold are force-queued for re-audit — the more load-bearing a record, the more often it is checked. Outcome backfill that contradicts `expected_outcome` triggers review of the record's assumptions | Supersede with a corrected record and **cascade**: Fowler's warning that *"bitemporal history alone isn't enough"* applies directly — downstream decisions computed from a corrected value are not fixed by recording the correction (**FACT**). Walk the citation graph and notify every decision that relied on it |
| **Low extraction precision** — the extractor produces mostly noise, or mislabels non-decisions as decisions | High | **High** (see failure mode 1) | Precision-first thresholds: extract fewer, higher-confidence decisions. Human ratification queue as the hard gate. Per-domain prompt/schema tuning against a labelled set before rollout | Precision and recall measured against a hand-labelled corpus per domain, *before* launch and continuously after. **Ratifier rejection rate is the leading indicator** — if ratifiers reject most proposals, precision is too low and they will abandon the queue | Raise the confidence threshold (trading recall for precision); narrow to the domains where precision clears the bar; in the worst case switch to human-initiated extraction ("capture this thread as a decision") until precision recovers |
| **Assumption decay** — records remain formally valid while the world they described has changed | Medium | **High** | Assumptions modelled as first-class fields with `still_holds` and `last_checked`. Scheduled re-validation prompts to the named owner. Argote, Beckman & Epple (1990): *"knowledge acquired through production depreciates rapidly"* (**FACT**) — memory is not a stock that accumulates by itself | Age-since-last-checked distribution across active records, reported as a portfolio health metric. Alert on high-citation records with stale assumption checks | Downgrade confidence automatically past a staleness threshold and label it in the UI; require re-ratification before the record can be cited as current |

---

## 2. Risk Register — Security, Privacy, and Permissions

| Risk | Impact | Probability | Mitigation | Detection | Recovery |
|---|---|---|---|---|---|
| **Permission leakage** — a user retrieves content they are not entitled to see | **Critical** | **Medium** | ACLs enforced as a **join predicate inside each retriever's SQL**, never as a prompt instruction (P4) and never as a post-filter over top-k. Fail closed: if ACL ingestion fails, content is not indexed. ACLs propagated to **every chunk row** — Microsoft documents that when a skillset chunks documents, ACL fields must be moved to index projections or chunk-level references are not filtered (**FACT**). This is where most home-grown RAG systems leak | **Permission-leakage tests are a hard release gate and must return zero.** Automated adversarial suite: for each restricted record, assert invisibility to unauthorized principals across lexical, dense, and structured retrievers independently. Immutable audit log of identity, scope applied, records touched | Revoke index; re-crawl with corrected ACLs; use the audit log to determine exactly which principals saw which records — this is why the audit log must be immutable and complete. Notify per policy and, if personal data is involved, per DPDP breach duties |
| **Stale ACL / "new enemy" problem** — a person moves from Brand A to Brand B, is removed from a channel, but the index still serves them Brand A content posted after their removal | High | **Medium** | Group-based rather than user-enumerated ACLs (also forced by real-world caps — Vertex AI Search documents a hard limit of **3,000 readers per document**, **FACT**). Scheduled ACL re-sync with a bounded staleness window that is documented, not assumed to be zero. Zanzibar's zookie/consistency-token model is the reference design for ordering ACL and content updates (**FACT** on the design concept) | Permission-drift job comparing source-system ACLs to indexed ACLs; alert on divergence. Reconciliation counts reported weekly | Immediate targeted re-sync for the affected principals and objects; fail closed for the affected scope until reconciled |
| **Legacy over-permissioning surfaced by semantic retrieval** | High | **High** | This is not a bug in the system; it is a pre-existing condition the system exposes. Microsoft's official Copilot deployment blueprint makes its **first pillar "Remediate oversharing"** (**FACT**). The mechanism matters more than any statistic: retrieval does not bypass permissions — it respects them exactly, and *that* is the problem. Security through obscurity was load-bearing, and semantic retrieval removes it. **Budget a permission-hygiene remediation phase before go-live, not after** | Pre-ingestion audit: enumerate documents readable by "all staff" or by unexpectedly broad groups; report the count before indexing anything | Do not index the affected scopes until remediated. This is a schedule risk, and it should be surfaced as one in the plan rather than absorbed silently |
| **Prompt injection via ingested content** | **Critical** | **High** | See §3. All ingested content is untrusted by construction. Content passed as delimited data, never as instructions. Synthesis node has **no tool access and no network egress**. Markdown image/link auto-rendering disabled. LLM Map-Reduce pattern: one isolated sub-agent per document with constrained structured output, so a poisoned document is contained to its own sandbox (**FACT** — *Design Patterns for Securing LLM Agents*, arXiv:2506.08837) | Injection-pattern detection at ingestion flags documents for human review — **as a signal, not a boundary**. Anomaly detection on outbound link/image attempts. Red-team suite run per release, including adaptive multi-turn attacks, not single-shot | Quarantine the source document and everything derived from it; invalidate affected extractions; re-run the ratification queue for that source. Rotate any credential that could have been in context |
| **Malicious or poisoned documents** — an attacker (including a contractor, or anyone in a shared external channel) plants a fabricated "decision" to steer future decisions | High | **Medium** | Human ratification is the primary control: a fabricated decision cannot become authoritative without a named human accepting it. Provenance is mandatory — every record traces to a source artifact with author identity. Extraction from external/shared channels is treated as a lower trust tier | Provenance anomalies (author outside the expected group; record created from a channel with a single member — the exact Slack AI attack shape). Ratifier challenges as a monitored event | Retire the record and everything that cites it; walk the citation graph; audit all extractions from the same source and author |
| **Cross-brand data leakage via generalization** — Brand A's confidential specifics reach Brand B | **Critical** | **Medium** | Brand isolation is the default boundary; the portfolio tier is opt-in and contains **only ratified generalizations** (P7). Brand identifiers, supplier and partner names stripped before human review. **Human ratification is mandatory with no exceptions.** Context-difference panel required on every cross-brand surfacing | Automated re-identification check on every candidate generalization (does the de-identified text still uniquely identify a supplier or SKU?). Sampled human audit of the portfolio tier | Withdraw the generalization, purge from the portfolio tier and from any embeddings derived from it, and notify the originating brand owner |
| **Embedding-space leakage / cross-tenant vector contamination** | High | **Low–Medium** | OWASP LLM Top 10 2025 **LLM08 (Vector and Embedding Weaknesses)** is the risk most proposals forget (**FACT**). Brand scope enforced as a pre-filter predicate on the vector search, not by post-filtering ANN results. Separate index namespaces per sensitivity tier | Adversarial nearest-neighbour probes: can a Brand B principal retrieve a Brand A vector by any query? Part of the same hard gate as permission leakage | Re-embed the affected namespace under corrected scoping; treat as a permission-leak incident with the same notification path |
| **PII ingested without a lawful basis, or not erasable** | **Critical** | **Medium** | PII detection at ingestion with configurable redaction. Deletion designed to propagate to chunks **and vectors** from day one — retrofitting erasure into an embedding store is ruinously expensive. Data-residency posture documented for an India-based operator | Periodic PII scan of the index (not just of the pipeline). Erasure-request drill: run one end to end and time it, before go-live | Documented erasure path exercised on a schedule, not first attempted under a live request |

---

## 3. Prompt Injection: Stated Honestly

**Prompt injection is not a solved problem, and we do not claim it is.** Any proposal that presents
it as handled is either unaware of the literature or hoping the reviewer is. The architecture limits
blast radius rather than claiming immunity.

### What the evidence actually says

| Evidence | Finding | Label |
|---|---|---|
| **CaMeL** — *Defeating Prompt Injections by Design*, Debenedetti et al. (Google DeepMind / ETH), arXiv:2503.18813 | Capability-based enforcement at tool-call time achieves **provable** injection resistance — at **77% of AgentDojo tasks solved vs 84% undefended**. **Provable security costs ~7 points of task success** | **FACT** (abstract read directly) |
| **Anthropic**, *How we contain Claude across products*, 25 May 2026 | Claude Opus 4.7 at ~**0.1% attack success on a single attempt**, rising to **5–6% after 100 adaptive attempts**. Explicit: *"protection in the model layer will never be 100% effective, which is why it can't stand alone"* | **FACT** that Anthropic publishes this; **VENDOR-REPORTED** for the percentages |
| **Simon Willison**, *The lethal trifecta for AI agents*, 16 June 2025 | On guardrail vendors claiming ~95% detection: ***"95% is very much a failing grade"*** for security. The trifecta that must not co-exist: **private data access + untrusted content exposure + external communication** | **FACT** |
| **PromptArmor**, *Data exfiltration from Slack AI via indirect prompt injection*, August 2024 | An attacker posts injection text in a public channel they alone inhabit; because retrieval spans public channels the user never joined, it lands in the same context as the victim's **private** channel data, and the model is induced to render a markdown link with secrets in the URL. **Slack rejected the report, stating the retrieval scope is "intended behavior."** | **FACT** (primary write-up with the vendor response quoted) |
| **Rehberger**, markdown-image exfiltration | Injection induces the model to emit an image tag pointing at an attacker server with stolen data in the query string; the UI auto-renders it and the browser silently issues the request. Google's fix: **stop rendering image tags entirely** | **FACT** |
| **Greshake et al.**, arXiv:2302.12173 | Establishes indirect prompt injection as a threat class | **FACT** |

### The three numbers that set our posture

1. **~7 points of task success** is the honest price of provable resistance. We accept degraded
   capability where the alternative is unbounded risk, and we say so rather than pretending the
   trade-off does not exist.
2. **0.1% → 5–6% under 100 adaptive attempts** quantifies why model-layer defence cannot stand
   alone. An attacker with a portfolio of 30 brands' worth of ingested content is, by definition, an
   attacker with many attempts.
3. **95% is a failing grade.** Detection-based guardrails are a signal for triage, never a security
   boundary. We do not count injection-pattern detection as a control in the register above; it is
   listed under *Detection*, deliberately.

### Why the Slack case is directly, not analogously, relevant

Think9 Brain ingests Slack. The PromptArmor attack does not require a compromised account, a
malicious insider with elevated access, or a novel technique — it requires a public channel and a
retrieval scope that spans it. Two consequences we design for:

- **"Public channel" ≠ "trusted content."** Every message, comment, transcript and shared document
  across 30+ brands — including anything touched by contractors or shared external channels — is
  attacker-authorable text that will enter a context window.
- **The risk cannot be outsourced to the platform.** Slack classified the retrieval scope as
  *intended behavior*. There is no vendor fix arriving. Think9 owns this control or nobody does.

### The controls that follow

Willison's frame is the cleanest available: Think9 Brain has legs 1 (private data access) and 2
(untrusted content exposure) **by construction** — they are the product. Therefore **the security
posture reduces largely to rigorously controlling leg 3: egress.**

| Control | Implementation | Why |
|---|---|---|
| No egress from the synthesis node | No tool access, no network calls, no outbound HTTP from the node that has seen retrieved content | Closes leg 3 at the architectural level rather than by filtering |
| No auto-rendered markdown images or links | Renderer strips image tags; links restricted to an allowlist of known-internal hosts and never auto-fetched | The concrete implementation of the Rehberger fix. Cheap, decisive |
| Egress allowlists as **capability grants**, not destination filters | Following Anthropic's containment framing (**FACT**) | A destination blocklist is unbounded; a capability grant is enumerable |
| Context minimization | Retrieved content is scoped to the resolved permission and time predicate before entering context; nothing extra is included "just in case" | Fewer untrusted tokens in context is a direct reduction in attack surface — and also mitigates context rot (**FACT** — Anthropic, *Effective Context Engineering*) |
| LLM Map-Reduce for extraction | One isolated sub-agent per document, constrained structured output schema | A poisoned document is contained to its own sandbox and cannot influence the extraction of any other document |
| Human ratification before authority | P2 | The last line: a successful injection can produce a *provisional* record, but not an *authoritative* one |

**Residual risk we accept and state:** a successful injection can still corrupt a single extraction,
consume the ratifier's attention, or degrade an answer. We assess that it cannot, under this
architecture, exfiltrate data (no egress) or unilaterally write authoritative memory (ratification
gate). That is a bounded claim, and it is the one we are willing to defend.

---

## 4. Risk Register — Operational, Model, and Vendor

| Risk | Impact | Probability | Mitigation | Detection | Recovery |
|---|---|---|---|---|---|
| **Over-reliance / automation bias** — users accept the Brain's output without independent judgement | High | **High** | Confidence is displayed, and low-confidence answers are visually distinct rather than merely annotated. Abstention is normal and unpenalized. The context-difference panel **explicitly declines to recommend copying** when contexts differ materially — a system that says "Brand A did X, so do X" is actively harmful. Accountability stays with the named human approver, structurally: the system produces briefs, never approvals | Acceptance rate segmented by decision materiality — **high acceptance concentrated in high-stakes decisions is a warning signal, not a success metric**. Track whether users open cited evidence or accept the summary blind | Introduce friction on high-materiality decisions: require the approver to acknowledge specific evidence before sign-off. Periodically inject known-uncertain cases into review to test whether humans are still checking |
| **Model failure, deprecation, or behavioural drift** | High | **High** (on the timescale of this system; provider model lifecycles are shorter than enterprise memory lifecycles) | Provider-gateway abstraction with a deterministic offline mode, so the system remains demonstrable and testable without any provider. Model identifiers pinned and version-recorded on every generated artifact, so any output can be attributed to the model that produced it. Golden eval set re-run as a release gate on every model change | Continuous golden-set scoring; alert on regression beyond a pre-registered threshold. Deprecation notices tracked as a standing dependency | Pin to the prior model version; fall back to a second provider or to deterministic retrieval-only mode (degraded but honest — retrieval with citations and no synthesis). Re-ratify any records extracted by a model version that failed the gate |
| **Latency** — the system is slower than asking a colleague | Medium | **Medium** | Deterministic-first pipeline (P5): permission, temporal, and fusion stages are SQL, not inference. Reranking is optional and staged — Anthropic's contextual-retrieval decomposition shows the lexical channel buys a large share of the gain at essentially zero marginal query-time cost while reranking adds latency and spend (**VENDOR-REPORTED**), which is exactly our Phase 1 / Phase 2 line. Streamed partial answers | p50/p95/p99 latency per pipeline node, not just end-to-end — node-level attribution is what makes this fixable. Compare against the human baseline measured in `10-business-impact.md` §4 | Degrade gracefully: drop reranking, then graph expansion, before dropping correctness stages. **Permission and temporal validation are never skipped for latency** |
| **Cost** — per-query and ingestion economics do not hold at 30+ brands | Medium | **Medium** | Deterministic work stays out of the model. Extraction is batch and asynchronous, not per-query. Candidate detection for contradictions is deterministic so the expensive LLM step runs on a small candidate set rather than the corpus. Contextual indexing has a published unit cost (**$1.02 per million document tokens**, **VENDOR-REPORTED**) making ingestion cost estimable in advance | Cost per query, per ingested document, and per ratified record, tracked as first-class metrics with per-brand attribution. Budget alerts. OWASP LLM10 (Unbounded Consumption) as an explicit threat | Rate limits and per-brand budgets; reduce retrieval breadth; move reranking behind a materiality threshold so only high-stakes queries pay for it |
| **Vendor lock-in** | Medium | **Medium** | Postgres as the single source of truth — data is portable by definition. Provider gateway for LLM access. Adopt-don't-build components chosen with licences verified (Unstructured, Apache-2.0). **ParadeDB `pg_search` was evaluated and rejected on AGPLv3 licensing** — an example of the diligence being real rather than claimed. Graphiti evaluated and declined because it backs onto Neo4j/FalkorDB/Neptune and **not Postgres**, which would split the source of truth across two consistency domains | Periodic portability drill: export the full decision corpus and re-import into a clean instance | The corpus is the asset and it is in Postgres. Re-platforming the retrieval or synthesis layer does not require re-extracting institutional memory |
| **Benchmark-driven vendor selection** — choosing a memory or retrieval vendor on published numbers | Medium | **Medium** | Across three publications the same agent-memory system was scored at **84%, 58–66%, and 75%** depending on who ran the evaluation — a spread exceeding any claimed inter-system difference (**VENDOR-REPORTED**, but the methodological critiques are independently checkable). Think9 evaluates on **its own decision corpus**. LongMemEval (ICLR 2025) is the reference benchmark because it is non-vendor-authored, peer-reviewed, and explicitly tests temporal reasoning and knowledge updates (**FACT**) | Any vendor claim reproduced in-house before it influences a decision | Re-run selection against the internal golden set; treat published benchmarks as marketing until reproduced |

---

## 5. Risk Register — Organizational and Compliance

| Risk | Impact | Probability | Mitigation | Detection | Recovery |
|---|---|---|---|---|---|
| **Nobody ratifies → memory goes stale** | **Critical** | **High** (see failure mode 2) | Ratification is a **named role with allocated time**, budgeted as `C_ratify` in `10-business-impact.md` §5 F9 — not volunteer work. Ratification embedded in tools people already use (the co-location principle from Thoughtworks' lightweight-ADR guidance, **FACT** for ring and date), not a separate destination to remember. AWS's ADR process is the operational template: named owner per record, review opening with a **10–15 minute silent read** (**FACT**). Records auto-expire to low confidence rather than silently persisting as authoritative | **Queue depth and queue age are the primary health metrics of the entire system** — more diagnostic than any retrieval score. Ratification latency distribution; share of active records past their re-validation date; ratifier participation by brand | Reduce extraction volume to match actual ratification capacity — **a smaller trustworthy corpus beats a large stale one**. Escalate to the accountable owner. If capacity cannot be secured for a domain, stop extracting in that domain rather than accumulating unratified debt |
| **Adoption never reaches critical mass** | **Critical** | **High** (see failure mode 3) | Land where the pain is sharpest and the answer is verifiable (supplier and formulation history), not everywhere at once. Answer must beat the alternative — asking a senior colleague — on both latency and trust. Instrument A and ρ from day one. Do **not** mandate usage: a mandated query before approval produces 100% adoption and zero value | A (adoption) and ρ (usable-answer rate) per brand and per decision class; depth metrics (evidence opened, session dwell) alongside breadth; repeat-user rate at 30/90/180 days to separate novelty from habit | Narrow scope to the highest-value decision class and re-establish trust there before expanding. Treat non-adoption as a product-quality signal, not a training problem |
| **Ratifier fatigue from low extraction precision** | High | **High** | The two failure modes compound: low precision floods the queue with noise, ratifiers disengage, memory goes stale. Precision-first thresholds exist specifically to protect ratifier attention as the scarcest resource in the system | Ratifier rejection rate is the joint leading indicator for both failures. Rising rejection rate plus falling participation is the signature of the compound failure | Raise the extraction confidence threshold immediately; this is the intended control lever, and it should be pulled early rather than after ratifiers have quit |
| **Conway's Law — the system mirrors org silos** | Medium | **Medium** | *"Any organization that designs a system will produce a design whose structure is a copy of the organization's communication structure"* (Conway, 1968 — **FACT**, fetched from the author's own site). If brand teams do not talk, a cross-brand memory layer built by them will not either. The portfolio tier therefore needs a portfolio-level owner, not a federation of brand owners | Cross-brand citation counts. If generalizations are never cited outside their originating brand, the transfer boundary is decorative | Assign explicit portfolio-level ownership of the generalization tier with its own mandate and budget |
| **Tacit knowledge is assumed to be capturable** | Medium | **Medium** | Snowden (2002): *"We are reaching the end of the second generation of knowledge management, with its focus on tacit-explicit knowledge conversion"* (**FACT**). Design consequence: the Brain must also **route people to people**, not only serve content. The transactive-memory directory ("who knows what") is a first-class feature, not a fallback | Share of sessions resolved by a person-referral rather than content. A healthy system has a non-trivial referral rate; a zero referral rate means the system is over-claiming | Strengthen the directory layer. Abstention plus "here is who would know" is a correct and valuable answer |
| **DPDP (India) compliance failure** | **Critical** | **Medium** | See §7 | Ingestion-scope review with counsel before go-live; PII scanning of the index; erasure drill exercised end to end | Halt ingestion of the affected scope; execute the documented erasure path; notify per the breach-notification duty as advised by counsel |

---

## 6. How This Fails — the three realistic failure modes

Everything above is a register. This section is the honest prose, and it is the section we would
want a sceptical reviewer to hold us to.

**The framing comes from the literature, not from us.** Chua & Lam (2005), *Why KM Projects Fail: A
Multi-Case Analysis* (*Journal of Knowledge Management* 9(3), 6–17), found that failure factors
cluster into **four types — technology, culture, content, and project management** — across an
initiation/implementation/integration lifecycle (**FACT**, Crossref abstract; a five-case
qualitative framework, not a frequency claim).

**Technology is one of four.** Most "AI knowledge layer" pitches address only that one, because it
is the one the vendor sells. Two of our three realistic failure modes are *culture* and *content*
failures, and they are the two we consider most likely. We have deliberately not repeated the
ubiquitous "50–70% of KM initiatives fail" claim, because we could locate no primary source for it
(`research/sources.md` §0).

### Failure mode 1 — Extraction precision too low to be trusted

*Chua & Lam type: content (with a technology root cause).*

The system reads Slack threads, meeting transcripts and memos and proposes structured decision
records. If those proposals are frequently wrong — a discussion mistaken for a commitment, a
rationale assembled from the wrong part of a thread, the loudest participant recorded as the
approver — the system fails immediately and permanently.

The failure is not gradual, and this is what makes it dangerous. Trust in a memory system is
asymmetric: it is established slowly and destroyed by a small number of confident errors. A brand
lead who is burned once by a fabricated rationale will not return, and will tell colleagues. **The
corpus does not need to be mostly wrong to be abandoned; it needs to be wrong in a way that is
visible and embarrassing.**

The second-order effect is worse than the first. Low precision floods the ratification queue with
noise. Ratifiers experience the queue as a chore that produces mostly rejections, disengage, and
failure mode 1 becomes failure mode 2. **These two failures are coupled, not independent** — which
is why we treat ratifier rejection rate as the single most important early-warning metric in the
system.

Why we still think it is tractable, stated carefully: the task is not open-ended reading
comprehension. It is extraction against a fixed schema, over a narrow set of decision domains, with
a human gate before anything becomes authoritative. Precision is measurable against a hand-labelled
set *before* rollout, and the confidence threshold is a tunable that trades recall for precision.
The honest position is that **we do not know today whether precision clears the trust bar on
Think9's actual corpus, and no benchmark can tell us — only a labelled sample of Think9's own Slack
and transcripts can.** That measurement is the first gate in the plan, and if it fails, the correct
response is to narrow to human-initiated capture rather than to ship a system nobody trusts.

### Failure mode 2 — Nobody ratifies, so memory goes stale

*Chua & Lam type: culture and project management. This is the classic knowledge-management
document-graveyard failure, and it is the one we consider most likely.*

Design principle P2 requires a named human to ratify a provisional record before it becomes
authoritative. That control is what prevents the system from becoming a confidently-wrong knowledge
base. It is also a recurring labour cost imposed on people whose day job is running a brand, whose
incentives are quarterly, and for whom the benefit of ratification accrues to someone else, later,
possibly in a different brand.

This is the exact shape of every knowledge-management graveyard ever built. Wiki, Confluence,
Notion, SharePoint — the technology was never the problem. The content decayed because curation was
nobody's job, and once a fraction of it was visibly wrong, the rest became untrustworthy by
association. Argote, Beckman & Epple's finding that *"knowledge acquired through production
depreciates rapidly"* (**FACT**) is the mechanism: memory is not a stock that accumulates on its
own. Nonaka's point is the complement — individuals create knowledge and *"the organization's role
is to amplify and articulate it"* (**FACT**). **Storage is not articulation.**

There is a tempting bad answer: drop ratification and let the model's output be authoritative. That
converts failure mode 2 into failure mode 1 at portfolio scale, and it is precisely the trade the
architecture refuses to make.

The controls we actually have are unglamorous, which is a point in their favour:

| Control | Why it might work | Why it might not |
|---|---|---|
| Ratification as a **named role with allocated time** | Makes the cost explicit and budgeted (`C_ratify`) rather than assumed away | Requires Think9 to fund it against competing priorities. If leadership treats it as free, it does not happen |
| **Co-location** — ratification inside tools people already use | Thoughtworks' lightweight-ADR guidance keeps records in source control precisely so they stay in sync (**FACT**) | Every integration surface is engineering cost, and the friction floor is not zero |
| **Ratify at the moment of decision**, not in a batch backlog | The rationale is fresh and the owner is present; catching the decision when it happens is far cheaper than reconstructing it later | Requires detecting the decision in near-real-time, which depends on failure mode 1 being solved first |
| **Auto-expiry to low confidence** | Stale records degrade visibly instead of masquerading as current | A corpus that mostly reads "low confidence" is not useful either — this is damage limitation, not a solution |
| **Structural separation from performance evaluation** | TC 25-20's lesson: *"an AAR is not a critique"* (**FACT**) — candour is sustainable only because the ritual is separated from evaluation | Requires genuine leadership discipline. If ratified records become an audit trail used against people, honest capture stops instantly |

We are not claiming these solve it. We are claiming that the failure is named, has an owner, has a
budget line, and has a leading indicator (queue age) that will show the problem months before the
corpus is dead. That is a materially better position than discovering it at the end of year one.

### Failure mode 3 — Adoption never reaches critical mass

*Chua & Lam type: culture.*

The value of institutional memory is superlinear in participation. A corpus covering three brands
is a curiosity; one covering thirty is infrastructure. Below some threshold, a query is more likely
to return nothing useful than something useful, users learn that the system does not have answers,
and usage collapses — and it collapses to a floor from which recovery is very hard, because the
learned behaviour ("I checked once, it had nothing") persists long after the corpus improves.

Both value terms in the realized-hours formula are adoption terms: `H_real = D × R × Δ × A × ρ`. If
`A` is small, no amount of Δ rescues the business case. **Adoption is not a rollout detail. It is a
multiplicative term in the value model.**

The system also competes with an incumbent that is genuinely good: asking a senior colleague. That
incumbent is fast, high-trust, conversational, and handles ambiguity gracefully. It fails only at
scale and on availability — which is exactly the wedge, and exactly why the answer must be
*verifiably* right rather than merely plausible.

What we would do about it, and its limits:

- **Land narrow.** One decision class where the pain is sharpest and the answer is checkable —
  supplier and formulation history. Verifiability matters more than breadth in the first ninety
  days, because early users must be able to confirm the system is right.
- **Beat the alternative on trust, not just speed.** An answer with sources beats a faster answer
  without them, because the user can verify it once and then stop verifying.
- **Do not mandate.** Mandated consultation before approval produces `A = 1` and no value, and it
  destroys the metric's diagnostic power at the same time.
- **Treat non-adoption as a product signal.** If people do not use it, the honest reading is that
  the answers are not good enough — not that users need more training.
- **Instrument depth, not just breadth.** Repeat usage at 90 and 180 days separates habit from
  novelty; the 30-day number will look good regardless and should not be reported as a result.

Szulanski (1996) is the caution that applies here too (**FACT**, 271 observations across 122
transfers in 8 companies): the barriers to internal knowledge transfer were **absorptive capacity,
causal ambiguity, and arduous relationships between source and recipient** — not motivation. A
system that fixes only *distribution* fixes none of the three. Capturing rationale attacks causal
ambiguity directly, which is the strongest theoretical reason to expect adoption to be better than
for a plain search tool — and it addresses one of the three barriers, not all three.

---

## 7. DPDP (India) — Compliance Risk, With Its Verification Gap Stated

**Nothing in this document is legal advice.** Everything below must be confirmed by qualified
Indian counsel against the gazetted text before it informs any decision.

### The verification gap, stated up front

**Every primary Government of India URL we attempted returned HTTP 403 to automated verification** —
`meity.gov.in`, `indiacode.nic.in`, and `pib.gov.in` alike. Consequently **section numbers, penalty
figures, and the Rules phasing below come from secondary sources and are marked PARTIALLY
VERIFIED.** We flag this rather than presenting secondary reporting as primary text, because a
proposal that cites a statute it could not read is doing the same thing as one that cites a
statistic it could not trace.

What we can state with confidence: the Digital Personal Data Protection Act received assent on
**11 August 2023**, and the DPDP Rules were notified in the Gazette on **14 November 2025**.

### Structure as reported by secondary sources — PARTIALLY VERIFIED

| Provision (as reported) | Substance (as reported) | Consequence for Think9 Brain |
|---|---|---|
| S.7 — legitimate uses, **including employment-related purposes** | A processing basis distinct from consent | **The single biggest feasibility dependency in this proposal.** Whether ingesting employee Slack and meeting transcripts sits within the employment-purpose basis, or requires per-employee consent, determines whether the corpus can exist at all. **Counsel must answer this before ingestion begins, not after.** |
| S.8 — Data Fiduciary duties: reasonable security safeguards, breach notification | Affirmative security obligation | An over-permissioned AI index is squarely a compliance failure, not merely a hygiene problem. This is what makes the permission-hygiene remediation phase a legal requirement rather than a nice-to-have |
| S.10 — Significant Data Fiduciary | India-based DPO, DPIA, independent audit | Whether Think9 is designated triggers a materially heavier governance load. Counsel must advise on designation |
| S.11–14 — data principal rights, **including erasure** | Erasure must actually delete | Deletion must propagate to derived chunks **and vectors**. Ruinously expensive to retrofit — which is why it is a day-one design constraint, not a Phase 3 item |
| S.16 — cross-border transfer, negative-list model | Transfers permitted except to notified restricted territories | Constrains model-provider and hosting choices. Data-residency posture must be documented and reviewed as provider regions change |

### Design consequences we build for regardless of the verification gap

1. **Assume the security-safeguards duty binds.** Permission hygiene before go-live is treated as a
   compliance gate, not an optimization.
2. **Assume erasure must propagate to embeddings.** Build the deletion path first, and exercise it
   in a drill before go-live rather than discovering its cost under a live request.
3. **Assume the employment-purpose basis is contested until counsel confirms it.** Scope the first
   phase to source material where the lawful basis is least ambiguous, and treat broad Slack
   ingestion as gated on that opinion.
4. **Governance skeleton:** NIST AI RMF 1.0's four functions — **Govern, Map, Measure, Manage**
   (**FACT**) — as a voluntary, uncontroversial structure. It is not a compliance certification and
   we do not present it as one.

---

## 8. Residual Risk We Accept

Stated explicitly, because a risk register with no accepted residual risk is not honest.

| Residual risk | Why we accept it | Bound on the damage |
|---|---|---|
| Prompt injection will occasionally succeed at corrupting a single extraction | No known defence is complete; CaMeL's provable resistance costs ~7 points of task success and even it is not free (**FACT**) | No egress from the synthesis node, so no exfiltration; ratification gate, so no authoritative write |
| Some hallucinated statements will reach users | Citation constraints and evidence floors reduce but do not eliminate this | Every claim is citation-backed and verifiable by the user in one click; flagged errors become permanent regression tests |
| Δ may turn out to be too small to justify the programme | This is a genuine possibility, not a rhetorical concession | The break-even test (`Δ_be`, `10-business-impact.md` §5 F10) is pre-registered, and we commit to the stop decision in advance |
| The DPDP position rests on secondary sources | Primary GoI URLs returned 403 to automated verification | Flagged as PARTIALLY VERIFIED; gated on counsel before ingestion; nothing here is legal advice |
| Adoption may not reach critical mass despite every mitigation | It is a behavioural outcome we do not control | Measured from day one via A and ρ; narrow landing zone limits sunk cost if it fails |

---

## 9. Pre-Launch Gates

Hard gates. Not passing one blocks the launch of the affected scope.

| # | Gate | Pass condition |
|---|---|---|
| 1 | **Permission leakage** | Automated adversarial suite returns **zero** leaks across lexical, dense, and structured retrievers, tested independently per retriever |
| 2 | **Extraction precision** | Measured against a hand-labelled sample of Think9's own corpus, per domain, meeting a threshold agreed with the ratifiers who will live with it — not a threshold we set for ourselves |
| 3 | **Temporal correctness** | `as_of` queries return the then-authoritative record across the full golden set; no overlapping-authority violations |
| 4 | **Permission hygiene** | Over-permissioned scopes enumerated and remediated **before** indexing, per Microsoft's "remediate oversharing" first pillar (**FACT**) |
| 5 | **Erasure drill** | A deletion request propagated end to end — records, chunks, and vectors — and timed |
| 6 | **Ratification capacity** | Named ratifiers with allocated time exist for every domain being extracted. **No capacity, no extraction in that domain** |
| 7 | **Baseline measured** | D, R, `f_i`, and `Δ_be` recorded before build completion, so improvement is provable rather than asserted |
| 8 | **Counsel sign-off** | Lawful basis for ingestion confirmed for the specific source systems in scope |
| 9 | **Egress controls verified** | No network egress from the synthesis node; markdown image/link auto-rendering disabled; verified by test, not by inspection |
| 10 | **Red-team pass** | Adaptive multi-turn injection suite run against the deployed configuration, with results recorded — including the failures |

---

*Every research claim above traces to `research/sources.md`. Claims investigated and rejected during
verification — including "2.5 hours per day searching", the "95% correlation" misattribution, and
"50–70% of KM initiatives fail" — are documented in that file's §0 and appear nowhere in this
document.*
