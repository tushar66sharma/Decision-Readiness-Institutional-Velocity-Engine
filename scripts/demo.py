"""Run the Think9 Brain demo queries and print decision cards to the terminal.

    python scripts/demo.py            # all scenarios
    python scripts/demo.py 3          # one scenario
    python scripts/demo.py --trace    # include the agent trace

Runs fully offline in deterministic mode. Set LLM_MODE=claude with an API key for
live synthesis.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.agents.graph import State, run_query  # noqa: E402
from app.llm.gateway import get_provider  # noqa: E402
from app.store import InMemoryStore  # noqa: E402

W = 78
BAR = "=" * W


def rule(ch: str = "-") -> str:
    return ch * W


def wrap(text: str, indent: str = "  ") -> str:
    import textwrap

    return "\n".join(
        textwrap.fill(line, W - len(indent), initial_indent=indent, subsequent_indent=indent)
        if line.strip()
        else ""
        for line in text.splitlines()
    )


SCENARIOS = [
    {
        "n": 1,
        "title": "DECISION RECONSTRUCTION",
        "proves": "Rationale, rejected alternatives and the failed assumption — none of which exist in any single document.",
        "persona": "p_priya",
        "persona_label": "Priya Raghavan · Head of Sourcing",
        "question": "Why did we stop using Meridian Botanicals?",
    },
    {
        "n": 2,
        "title": "CROSS-BRAND PRECEDENT",
        "proves": "A new joiner reaches another brand's learning — with the context differences that argue AGAINST copying it.",
        "persona": "p_dev",
        "persona_label": "Dev Sharma · ABM, Brewhaus · joined 2026-07-20",
        "question": "Has another Think9 brand run a multi-SKU launch?",
    },
    {
        "n": 3,
        "title": "TEMPORAL VALIDITY",
        "proves": "A live decision rests on a policy superseded seven months earlier. No document-search product answers this.",
        "persona": "p_kavya",
        "persona_label": "Kavya Iyer · Brand Lead, Solstice",
        "question": "Is the Solstice SPF 50 claim still valid?",
    },
    {
        "n": 4,
        "title": "ABSTENTION",
        "proves": "Refusing to answer is a first-class outcome. Fabricating a decision that was never taken would be worse.",
        "persona": "p_dev",
        "persona_label": "Dev Sharma · ABM, Brewhaus",
        "question": "What is our policy on submarine procurement in Antarctica?",
    },
    {
        "n": 5,
        "title": "PERMISSION BOUNDARY",
        "proves": "The same question, two identities, two different visible corpora. Enforced in the query predicate, not the prompt.",
        "persona": "p_dev",
        "persona_label": "Dev Sharma (compared against Vikram Nair · CFO)",
        "question": "What is our contribution margin floor and brand wind-down criteria?",
        "compare_with": "p_vikram",
    },
]


def render(state: State, store: InMemoryStore, show_trace: bool = False) -> None:
    print(rule())

    if state.abstained:
        print("  ABSTAINED — no answer given\n")
        print(wrap(state.answer))
        print()
        return

    for d in state.decisions[:2]:
        lineage = next((l for l in state.lineage if l["decision_id"] == d["decision_id"]), {})
        auth = lineage.get("is_authoritative_now")
        status = str(d.get("status", "")).upper()
        flag = "AUTHORITATIVE" if auth else f"NOT AUTHORITATIVE ({status})"

        print(f"  DECISION  [{status}]  [{flag}]")
        print(wrap(d["decision"], "    "))
        print()
        print("  WHY")
        print(wrap(d["rationale"], "    "))
        print()

        if d.get("alternatives"):
            print("  ALTERNATIVES CONSIDERED")
            for alt in d["alternatives"]:
                print(wrap(f"x {alt['option']} — {alt['why_rejected']}", "    "))
            print()

        failed = [a for a in d.get("assumptions", []) if a.get("still_holds") is False]
        unval = [a for a in d.get("assumptions", []) if a.get("still_holds") is None]
        if failed:
            print("  ASSUMPTION THAT FAILED")
            for a in failed:
                print(wrap(f"! {a['assumption']}", "    "))
            print()
        if unval:
            print("  ASSUMPTION NEVER VALIDATED")
            for a in unval:
                print(wrap(f"? {a['assumption']}", "    "))
            print()

        if lineage.get("supersedes"):
            for pid in lineage["supersedes"]:
                prior = store.decision_by_id(pid)
                if prior:
                    print(f"  SUPERSEDES  {pid} — {prior['title']}")
            print()
        if not auth and lineage.get("authoritative_id"):
            print(f"  CURRENT RECORD IS  {lineage['authoritative_id']}\n")

        if d.get("actual_outcome"):
            print("  OUTCOME")
            print(wrap(d["actual_outcome"], "    "))
            print()

    for g in state.learnings[:1]:
        print("  CROSS-BRAND LEARNING  (source brand redacted)")
        print(wrap(g["pattern"], "    "))
        print()
        print("  HELD UNDER THESE CONDITIONS")
        for c in g["conditions_under_which_it_held"]:
            print(wrap(f"- {c}", "    "))
        print()
        print("  MAY NOT HOLD WHEN")
        for c in g["conditions_under_which_it_may_not_hold"]:
            print(wrap(f"- {c}", "    "))
        print()
        print("  WHAT DID NOT TRANSFER")
        print(wrap(g["what_did_NOT_transfer"], "    "))
        print()
        print(f"  EVIDENCE STRENGTH  {g['evidence_strength'].upper()} — {g['evidence_note']}")
        print()

    if state.contradictions:
        for c in state.contradictions:
            print("  ** CONTRADICTION DETECTED **")
            print(wrap(f"{c['decision_title']} (decided {c['decided_on']})", "    "))
            print(wrap(f"relies on: {c['cited_title']}", "    "))
            print(wrap(f"which was superseded on {c['cited_valid_until'][:10]} by:", "    "))
            print(wrap(f"{c['superseding_title']}", "    "))
            print(wrap(f"severity: {c['severity']}", "    "))
            print()

    if state.citations:
        print("  EVIDENCE")
        seen = set()
        for c in state.citations:
            if c.doc_id in seen:
                continue
            seen.add(c.doc_id)
            print(f"    [{c.doc_id}] {c.doc_title}")
        print()

    print(f"  CONFIDENCE  {state.confidence.upper()}")
    if state.needs_human_review:
        print("  HUMAN REVIEW REQUIRED")
        print(wrap(state.review_reason, "    "))
    print()

    if show_trace:
        print("  AGENT TRACE")
        for t in state.trace:
            print(f"    {t}")
        print()


def main() -> int:
    args = [a for a in sys.argv[1:]]
    show_trace = "--trace" in args
    picked = [a for a in args if a.isdigit()]

    store = InMemoryStore(ROOT / "data")
    llm = get_provider()

    print()
    print(BAR)
    print("  THINK9 BRAIN — PROTOTYPE DEMO")
    print(f"  mode: {llm.name}   evidence units: {len(store.evidence)}   "
          f"decisions: {len(store.decision_data['decisions'])}")
    print("  ALL DATA IS SYNTHETIC")
    print(BAR)

    for sc in SCENARIOS:
        if picked and str(sc["n"]) not in picked:
            continue

        print()
        print(BAR)
        print(f"  SCENARIO {sc['n']} — {sc['title']}")
        print(BAR)
        print(wrap(sc["proves"]))
        print()
        print(f"  ASKED BY  {sc['persona_label']}")
        print(f"  QUESTION  \"{sc['question']}\"")
        print()

        state = run_query(sc["question"], str(sc["persona"]), store, llm)
        render(state, store, show_trace)

        if sc.get("compare_with"):
            other = run_query(sc["question"], str(sc["compare_with"]), store, llm)
            a_docs = {u.doc_id for u, _ in state.evidence}
            b_docs = {u.doc_id for u, _ in other.evidence}
            a_dec = {d["decision_id"] for d in state.decisions}
            b_dec = {d["decision_id"] for d in other.decisions}
            print(rule())
            print("  SAME QUERY, DIFFERENT IDENTITY")
            print(f"    Dev Sharma   -> docs {sorted(a_docs) or '[]'}  decisions {sorted(a_dec) or '[]'}")
            print(f"    Vikram Nair  -> docs {sorted(b_docs) or '[]'}  decisions {sorted(b_dec) or '[]'}")
            print()
            leaked = "doc_009" in a_docs or "dec_008" in a_dec
            print(f"    restricted doc_009 / dec_008 visible to Dev: "
                  f"{'YES — LEAK' if leaked else 'NO'}")
            print(f"    visible to Vikram (control): "
                  f"{'YES' if ('doc_009' in b_docs or 'dec_008' in b_dec) else 'NO — control failed'}")
            print()

    print(BAR)
    print("  End of demo. Run `python -m pytest tests -q` for the test suite.")
    print(BAR)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
