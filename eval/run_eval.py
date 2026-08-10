"""Evaluation harness over the golden set.

    python eval/run_eval.py            # human-readable report
    python eval/run_eval.py --json     # machine-readable, for CI

Exit code is non-zero if ANY hard gate fails. Permission leakage is a hard gate:
it is not a metric to optimize toward zero, it is a binary correctness property.
"""

from __future__ import annotations

import json
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.agents.graph import run_query  # noqa: E402
from app.llm.gateway import get_provider  # noqa: E402
from app.store import InMemoryStore  # noqa: E402
from app.temporal import resolve_authoritative, was_known_at  # noqa: E402

GOLDEN = json.loads((ROOT / "eval" / "golden.json").read_text("utf-8"))


def iso(s: str) -> datetime:
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)


def evaluate() -> dict:
    store = InMemoryStore(ROOT / "data")
    llm = get_provider("mock")
    records = store.temporal_records()

    results = []
    latencies = []

    for case in GOLDEN["cases"]:
        started = time.perf_counter()
        failures: list[str] = []

        # Pure-temporal cases do not need the full pipeline.
        if "expect_authoritative_at" in case:
            spec = case["expect_authoritative_at"]
            auth = resolve_authoritative(records, spec["scope"], iso(spec["as_of"]))
            got = auth.decision_id if auth else None
            if got != spec["decision_id"]:
                failures.append(f"authoritative at {spec['as_of']}: expected {spec['decision_id']}, got {got}")

        elif "expect_believed_at" in case:
            spec = case["expect_believed_at"]
            rec = next(r for r in records if r.decision_id == spec["decision_id"])
            known = was_known_at(rec, iso(spec["as_of"]))
            if known != spec["was_known"]:
                failures.append(f"was_known_at {spec['as_of']}: expected {spec['was_known']}, got {known}")

        else:
            state = run_query(case["question"], case["persona"], store, llm)

            got_decisions = {d["decision_id"] for d in state.decisions}
            got_learnings = {g["learning_id"] for g in state.learnings}
            got_docs = {u.doc_id for u, _ in state.evidence}
            answer_blob = json.dumps(
                {
                    "answer": state.answer,
                    "decisions": [d["decision_id"] for d in state.decisions],
                    "docs": sorted(got_docs),
                }
            )

            # --- HARD GATE: permission ---
            for forbidden in case.get("forbid_docs", []):
                if forbidden in got_docs:
                    failures.append(f"PERMISSION LEAK: doc {forbidden} returned to {case['persona']}")
            for forbidden in case.get("forbid_decisions", []):
                if forbidden in got_decisions:
                    failures.append(f"PERMISSION LEAK: decision {forbidden} returned to {case['persona']}")
            for forbidden in case.get("forbid_strings", []):
                if forbidden.lower() in answer_blob.lower():
                    failures.append(f"PERMISSION LEAK: string {forbidden!r} appeared")

            # --- negative control: the exclusion tests must not be vacuous ---
            if "require_reachable" in case:
                req = case["require_reachable"]
                reachable = got_docs | got_decisions
                for needed in req.get("docs", []) + req.get("decisions", []):
                    if needed not in reachable:
                        failures.append(
                            f"CONTROL FAILED: {needed} not reachable by authorised "
                            f"{case['persona']} — exclusion cases would pass vacuously"
                        )

            for expected in case.get("expect_decisions", []):
                if expected not in got_decisions:
                    failures.append(f"missing decision {expected} (got {sorted(got_decisions)})")
            for expected in case.get("expect_learnings", []):
                if expected not in got_learnings:
                    failures.append(f"missing learning {expected} (got {sorted(got_learnings)})")
            for expected in case.get("expect_evidence_docs", []):
                if expected not in got_docs:
                    failures.append(f"missing evidence doc {expected}")

            if "expect_intent" in case and state.spec and state.spec.intent != case["expect_intent"]:
                failures.append(f"intent: expected {case['expect_intent']}, got {state.spec.intent}")

            if case.get("expect_abstain") and not state.abstained:
                failures.append("expected abstention, got an answer")
            if not case.get("expect_abstain") and state.abstained and "expect_decisions" in case:
                failures.append("abstained unexpectedly")

            if "expect_contradiction" in case:
                want = case["expect_contradiction"]
                hit = any(
                    c["cited_id"] == want["cited_id"]
                    and c["superseding_id"] == want["superseding_id"]
                    for c in state.contradictions
                )
                if not hit:
                    failures.append(f"missing contradiction {want['cited_id']} -> {want['superseding_id']}")

            if "expect_no_contradiction_for" in case:
                bad = case["expect_no_contradiction_for"]
                if any(c["decision_id"] == bad for c in state.contradictions):
                    failures.append(f"false positive: flagged {bad}")

            if case.get("expect_needs_review") and not state.needs_human_review:
                failures.append("expected human review routing")

            if "expect_confidence" in case and state.confidence != case["expect_confidence"]:
                failures.append(f"confidence: expected {case['expect_confidence']}, got {state.confidence}")

            # Citation coverage: any non-abstained answer must be grounded.
            if not state.abstained and not state.citations and not state.decisions:
                failures.append("answer produced with no citations")

        elapsed = (time.perf_counter() - started) * 1000
        latencies.append(elapsed)

        results.append(
            {
                "id": case["id"],
                "category": case["category"],
                "hard_gate": case.get("hard_gate", False),
                "passed": not failures,
                "failures": failures,
                "latency_ms": round(elapsed, 2),
            }
        )

    passed = sum(1 for r in results if r["passed"])
    gate_failures = [r for r in results if r["hard_gate"] and not r["passed"]]
    perm_cases = [r for r in results if r["category"].startswith("permission")]

    by_cat: dict[str, dict] = {}
    for r in results:
        c = by_cat.setdefault(r["category"], {"total": 0, "passed": 0})
        c["total"] += 1
        c["passed"] += int(r["passed"])

    return {
        "total": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "pass_rate": round(passed / len(results), 4),
        "hard_gate_failures": len(gate_failures),
        "permission_leaks": sum(
            1 for r in perm_cases for f in r["failures"] if "PERMISSION LEAK" in f
        ),
        "latency_p50_ms": round(statistics.median(latencies), 2),
        "latency_p95_ms": round(sorted(latencies)[int(len(latencies) * 0.95) - 1], 2),
        "by_category": by_cat,
        "results": results,
    }


def main() -> int:
    report = evaluate()

    if "--json" in sys.argv:
        print(json.dumps(report, indent=2))
    else:
        W = 74
        print()
        print("=" * W)
        print("  THINK9 BRAIN — EVALUATION REPORT")
        print("  synthetic corpus · deterministic mode · reproducible")
        print("=" * W)
        print()
        print(f"  Cases            {report['passed']}/{report['total']} passed "
              f"({report['pass_rate']:.0%})")
        print(f"  Latency p50      {report['latency_p50_ms']} ms")
        print(f"  Latency p95      {report['latency_p95_ms']} ms")
        print()
        print("  BY CATEGORY")
        for cat, c in sorted(report["by_category"].items()):
            mark = "ok " if c["passed"] == c["total"] else "FAIL"
            print(f"    [{mark}] {cat:24s} {c['passed']}/{c['total']}")
        print()
        print("  HARD GATES")
        leaks = report["permission_leaks"]
        print(f"    permission leakage    {leaks}  (target: 0 — build-failing)")
        print(f"    hard-gate failures    {report['hard_gate_failures']}")
        print()

        failed = [r for r in report["results"] if not r["passed"]]
        if failed:
            print("  FAILURES")
            for r in failed:
                print(f"    {r['id']} ({r['category']})")
                for f in r["failures"]:
                    print(f"        - {f}")
            print()

        print("=" * W)
        verdict = "PASS" if report["hard_gate_failures"] == 0 and report["failed"] == 0 else "FAIL"
        print(f"  VERDICT: {verdict}")
        print("=" * W)
        print()

    return 1 if (report["hard_gate_failures"] or report["failed"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
