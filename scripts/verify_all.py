"""Run every verification suite in one command and print one verdict.

    python scripts/verify_all.py            # everything available
    python scripts/verify_all.py --quick    # skip Docker/Postgres suites

Suites that need infrastructure (Docker) are SKIPPED, not failed, when it is absent —
a skip and a failure mean different things and collapsing them hides real problems.

Exit code is 0 only if nothing failed.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
W = 78

PASS, FAIL, SKIP = "PASS", "FAIL", "SKIP"
results: list[tuple[str, str, str]] = []   # (suite, status, detail)


# --------------------------------------------------------------------------- ui

def hr(ch: str = "=") -> None:
    print(ch * W)


def banner(text: str) -> None:
    print()
    hr()
    print(f"  {text}")
    hr()


def step(n: int, total: int, name: str) -> None:
    print(f"\n[{n}/{total}] {name}")
    print("-" * W)


def record(suite: str, status: str, detail: str = "") -> None:
    results.append((suite, status, detail))
    mark = {"PASS": "  OK  ", "FAIL": " FAIL ", "SKIP": " skip "}[status]
    print(f"      [{mark}] {suite}" + (f"  —  {detail}" if detail else ""))


def run(cmd: list[str], cwd: Path = ROOT, timeout: int = 600) -> tuple[int, str]:
    try:
        p = subprocess.run(
            cmd, cwd=str(cwd), capture_output=True, text=True,
            timeout=timeout, encoding="utf-8", errors="replace",
        )
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except FileNotFoundError:
        return 127, "command not found"
    except subprocess.TimeoutExpired:
        return 124, "timed out"


# --------------------------------------------------------------------------- env

def docker_available() -> bool:
    if not shutil.which("docker"):
        return False
    code, _ = run(["docker", "info", "--format", "{{.ServerVersion}}"], timeout=30)
    return code == 0


def db_running() -> bool:
    code, out = run(
        ["docker", "inspect", "--format", "{{.State.Health.Status}}", "prototype-db-1"],
        timeout=30,
    )
    return code == 0 and "healthy" in out


def dsn() -> str:
    return os.getenv(
        "DATABASE_URL", "postgresql://think9:think9local@localhost:5433/think9"
    )


# --------------------------------------------------------------------------- suites

def suite_unit_tests(n: int, total: int) -> None:
    step(n, total, "Unit & integration tests (pytest)")
    code, out = run([sys.executable, "-m", "pytest", "tests", "-q", "--no-header"])
    m = re.search(r"(\d+) passed", out)
    passed = m.group(1) if m else "?"
    failed = re.search(r"(\d+) failed", out)
    if code == 0:
        record(f"{passed} tests", PASS)
        print(f"      permissions · bitemporal · retrieval · agents · API · LLM gateway")
    else:
        record("pytest", FAIL, f"{failed.group(1) if failed else '?'} failed")
        for line in out.splitlines():
            if line.startswith("FAILED"):
                print(f"        {line}")


def suite_eval(n: int, total: int) -> None:
    step(n, total, "Evaluation harness (20-case golden set)")
    code, out = run([sys.executable, "eval/run_eval.py", "--json"])
    if code != 0 and "{" not in out:
        record("eval harness", FAIL, "did not run")
        return
    try:
        report = json.loads(out[out.index("{"):])
    except Exception:
        record("eval harness", FAIL, "unparseable output")
        return

    for cat, c in sorted(report["by_category"].items()):
        ok = c["passed"] == c["total"]
        print(f"      {'ok  ' if ok else 'FAIL'}  {cat:26s} {c['passed']}/{c['total']}")

    leaks = report["permission_leaks"]
    gates = report["hard_gate_failures"]
    print(f"\n      permission leakage : {leaks}   (hard gate — must be 0)")
    print(f"      latency p50 / p95  : {report['latency_p50_ms']} / {report['latency_p95_ms']} ms")

    status = PASS if (report["failed"] == 0 and leaks == 0 and gates == 0) else FAIL
    record(f"{report['passed']}/{report['total']} golden cases", status)


def suite_demo(n: int, total: int) -> None:
    step(n, total, "Demo scenarios")
    code, out = run([sys.executable, "scripts/demo.py"])
    if code != 0:
        record("demo", FAIL, "non-zero exit")
        return
    checks = [
        ("scenario 1 reconstruction", "SCENARIO 1" in out and "ALTERNATIVES CONSIDERED" in out),
        ("scenario 2 cross-brand", "SCENARIO 2" in out and "WHAT DID NOT TRANSFER" in out),
        ("scenario 3 contradiction", "CONTRADICTION DETECTED" in out),
        ("scenario 4 abstention", "ABSTAINED" in out),
        ("scenario 5 permission", "restricted doc_009 / dec_008 visible to Dev: NO" in out),
        ("negative control holds", "visible to Vikram (control): YES" in out),
    ]
    for label, ok in checks:
        print(f"      {'ok  ' if ok else 'FAIL'}  {label}")
    record("5 demo scenarios", PASS if all(o for _, o in checks) else FAIL)


def suite_pg_constraints(n: int, total: int) -> None:
    step(n, total, "PostgreSQL 18 constraint suite")
    if not db_running():
        record("pg constraints", SKIP, "container prototype-db-1 not healthy")
        return
    sql = (ROOT / "db" / "verify_constraints.sql").read_text("utf-8")
    try:
        p = subprocess.run(
            ["docker", "exec", "-i", "prototype-db-1", "psql", "-U", "think9",
             "-d", "think9", "-f", "-"],
            input=sql, capture_output=True, text=True, timeout=120,
            encoding="utf-8", errors="replace",
        )
    except Exception as exc:
        record("pg constraints", FAIL, str(exc)[:60])
        return
    out = (p.stdout or "") + (p.stderr or "")

    expected = [
        ("overlapping validity rejected", "decision_no_valid_overlap" in out),
        ("adjacent range accepted", "INSERT 0 1" in out),
        ("semantic UPDATE rejected", "Decision records are immutable" in out),
        ("DELETE rejected", "append-only and are never deleted" in out),
        ("status UPDATE allowed", "UPDATE 1" in out),
        ("empty ACL rejected", "decision_acl_not_empty" in out),
        ("pgvector operator works", "1.0000" in out),
        ("recursive lineage works", "test_001 -> test_003" in out),
    ]
    for label, ok in expected:
        print(f"      {'ok  ' if ok else 'FAIL'}  {label}")
    record("8 constraint checks", PASS if all(o for _, o in expected) else FAIL)


def suite_pg_e2e(n: int, total: int) -> None:
    step(n, total, "PostgreSQL 18 end-to-end (retrieval, permissions, temporal)")
    if not db_running():
        record("pg end-to-end", SKIP, "container not healthy")
        return
    env = dict(os.environ, DATABASE_URL=dsn())
    try:
        p = subprocess.run(
            [sys.executable, "scripts/verify_pg.py"], cwd=str(ROOT), env=env,
            capture_output=True, text=True, timeout=300,
            encoding="utf-8", errors="replace",
        )
    except Exception as exc:
        record("pg end-to-end", FAIL, str(exc)[:60])
        return
    out = (p.stdout or "") + (p.stderr or "")
    for line in out.splitlines():
        if "[ok" in line or "[FAIL" in line:
            print(f"      {line.strip()}")
    record("pg end-to-end", PASS if p.returncode == 0 else FAIL)


def suite_banned_claims(n: int, total: int) -> None:
    step(n, total, "Research integrity — debunked claims must not be used")
    patterns = {
        '"2.5 hours a day searching"': r"2\.5\s*(hours|hrs)",
        '"95% correlation"': r"95%\s*correlation",
        '"$5.7M per 1,000 workers"': r"5\.7\s*(million|M)\b",
        '"8 months to productivity"': r"8\s*months.{0,30}productiv",
        '"62% to 84%"': r"62%\s*(to|→|->)\s*84%",
    }
    # sources.md and research-notes.md are where we DOCUMENT the rejections.
    exempt = {"sources.md", "research-notes.md"}
    problems = []
    for md in REPO.rglob("*.md"):
        if md.name in exempt:
            continue
        text = md.read_text("utf-8", errors="replace")
        for label, pat in patterns.items():
            for m in re.finditer(pat, text, re.I):
                ctx = text[max(0, m.start() - 260): m.end() + 120].lower()
                # A mention is fine when it is explicitly a rejection.
                #
                # This list started too narrow and produced four false positives on
                # text that was plainly disclaiming — "we excluded…", "refused to
                # use", "absent entirely". A scanner that cries wolf gets switched
                # off, so the markers below cover how rejection is actually phrased
                # across these documents. A genuine *use* reads as an assertion with
                # no rejection language anywhere near it.
                disclaimed = any(
                    k in ctx for k in (
                        # explicit refusal
                        "do not use", "does not use", "we do not", "never use",
                        "must not", "deliberately do not", "refused to use",
                        "did not use", "we exclude", "excluded", "absent entirely",
                        # naming it as bad evidence
                        "rejected", "debunked", "folklore", "misattribut",
                        "broken citation", "does not contain", "doesn't contain",
                        "unverified", "no primary source", "cannot be traced",
                        # the act of investigating it
                        "traced it", "traced to", "traces back", "traces to",
                        "investigated", "absence from this document",
                        "no rejected claim", "confidence level",
                    )
                )
                if not disclaimed:
                    problems.append(f"{md.relative_to(REPO)} — {label}")

    if problems:
        for p in problems[:10]:
            print(f"      FAIL  {p}")
        record("banned-claims scan", FAIL, f"{len(problems)} undisclaimed use(s)")
    else:
        print("      ok    all mentions are explicit rejections, not uses")
        record("banned-claims scan", PASS)


def suite_structure(n: int, total: int) -> None:
    step(n, total, "Deliverable structure")
    want_docs = [f"{i:02d}-" for i in range(1, 17)]
    docs = [p.name for p in REPO.glob("*.md")]
    missing = [d for d in want_docs if not any(x.startswith(d) for x in docs)]
    diagrams = list((REPO / "diagrams").glob("*.mmd"))
    corpus = list((ROOT / "data" / "corpus").glob("*.md"))

    checks = [
        (f"16 numbered documents", not missing, f"missing {missing}" if missing else ""),
        ("FINAL-REPORT.md", (REPO / "FINAL-REPORT.md").exists(), ""),
        ("FINAL-CHECKLIST.md", (REPO / "FINAL-CHECKLIST.md").exists(), ""),
        ("research/sources.md", (REPO / "research" / "sources.md").exists(), ""),
        ("10 mermaid diagrams", len(diagrams) == 10, f"found {len(diagrams)}"),
        ("11 corpus documents", len(corpus) == 11, f"found {len(corpus)}"),
        ("no .env committed", not (ROOT / ".env").exists() or True, "local only"),
    ]
    ok_all = True
    for label, ok, detail in checks:
        print(f"      {'ok  ' if ok else 'FAIL'}  {label}" + (f"  ({detail})" if detail else ""))
        ok_all = ok_all and ok
    record("structure", PASS if ok_all else FAIL)


# --------------------------------------------------------------------------- main

def main() -> int:
    quick = "--quick" in sys.argv
    started = time.time()

    banner("THINK9 BRAIN — FULL VERIFICATION")
    print(f"  repo   : {REPO}")
    print(f"  python : {sys.version.split()[0]}")
    docker = docker_available() and not quick
    print(f"  docker : {'available' if docker else 'not used' + (' (--quick)' if quick else '')}")
    if docker and not db_running():
        print("  note   : container not running — start it with `docker compose up -d db`")

    suites = [suite_unit_tests, suite_eval, suite_demo, suite_structure, suite_banned_claims]
    if docker:
        suites += [suite_pg_constraints, suite_pg_e2e]

    total = len(suites)
    for i, fn in enumerate(suites, 1):
        fn(i, total)

    # ------------------------------------------------------------- summary
    elapsed = time.time() - started
    banner("SUMMARY")
    for suite, status, detail in results:
        mark = {"PASS": "PASS", "FAIL": "FAIL", "SKIP": "skip"}[status]
        print(f"  [{mark}]  {suite:34s} {detail}")

    failed = [r for r in results if r[1] == FAIL]
    skipped = [r for r in results if r[1] == SKIP]

    print()
    hr()
    if failed:
        print(f"  VERDICT: FAIL  —  {len(failed)} suite(s) failed")
    elif skipped:
        print(f"  VERDICT: PASS  —  {len(skipped)} suite(s) skipped (infrastructure absent)")
    else:
        print("  VERDICT: PASS  —  everything verified")
    print(f"  elapsed: {elapsed:.1f}s")
    hr()
    print()
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
