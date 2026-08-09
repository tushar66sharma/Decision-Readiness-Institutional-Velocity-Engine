"""Prove the two storage backends are interchangeable, not merely similar.

    docker compose up -d db && python scripts/seed_pg.py
    python scripts/verify_parity.py

The claim this script exists to test is the one the architecture rests on: that
permission enforcement, temporal resolution, lineage and the agent's reasoning are
IDENTICAL across backends, and only the physical retrieval differs. That claim is
cheap to assert and easy to get wrong — a single divergent field type or timezone
is enough to make the two disagree on screen while agreeing in the database.

So this compares them field by field on the same questions, as the same people,
and fails loudly on any difference.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.agents.graph import run_query  # noqa: E402
from app.llm.gateway import get_provider  # noqa: E402
from app.store import InMemoryStore, PostgresStore  # noqa: E402

DSN = os.getenv("DATABASE_URL", "postgresql://think9:think9local@localhost:5433/think9")
W = 78

# (person, question) — one per capability the system claims.
CASES = [
    ("p_priya", "Why did we stop using Meridian Botanicals?"),
    ("p_dev", "Has another Think9 brand run a multi-SKU launch?"),
    ("p_kavya", "Is the Solstice SPF 50 claim still valid?"),
    ("p_dev", "What is our policy on submarine procurement in Antarctica?"),
    ("p_dev", "What is our contribution margin floor and brand wind-down criteria?"),
    ("p_vikram", "What is our contribution margin floor and brand wind-down criteria?"),
]

failures: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"  [{'ok  ' if ok else 'FAIL'}] {name}")
    if detail:
        print(f"         {detail}")
    if not ok:
        failures.append(name)


def compare(label: str, mem, pg) -> None:
    check(label, mem == pg, "" if mem == pg else f"memory={mem!r}  postgres={pg!r}")


def main() -> int:
    llm = get_provider()
    mem_store = InMemoryStore(ROOT / "data")
    pg_store = PostgresStore(DSN)

    print("=" * W)
    print("  BACKEND PARITY — InMemoryStore vs PostgresStore")
    print("=" * W)

    print("\n0. REFERENCE DATA")
    compare("people", sorted(mem_store.people), sorted(pg_store.people))
    compare("brands", sorted(mem_store.brands), sorted(pg_store.brands))
    compare(
        "group membership",
        {k: sorted(v) for k, v in mem_store.group_members.items()},
        {k: sorted(v) for k, v in pg_store.group_members.items()},
    )
    compare("stats", mem_store.stats(), pg_store.stats())
    compare("lineage / citations", mem_store.citations(), pg_store.citations())

    print("\n1. TEMPORAL RECORDS — the bitemporal substrate")
    m_recs = {r.decision_id: r for r in mem_store.temporal_records()}
    p_recs = {r.decision_id: r for r in pg_store.temporal_records()}
    compare("same decision ids", sorted(m_recs), sorted(p_recs))
    for did in sorted(m_recs.keys() & p_recs.keys()):
        m, p = m_recs[did], p_recs[did]
        same = (
            m.scope_key == p.scope_key
            and m.valid_from == p.valid_from
            and m.valid_until == p.valid_until
            and m.status == p.status
            and m.superseded_by == p.superseded_by
            and tuple(sorted(m.supersedes)) == tuple(sorted(p.supersedes))
        )
        check(
            f"{did} temporal fields identical",
            same,
            "" if same else f"memory={m}\n         postgres={p}",
        )

    print("\n2. END-TO-END ANSWERS — same question, same identity, both backends")
    print("""
   What must be IDENTICAL: intent, abstention, confidence — the reasoning.
   What must NOT REGRESS: every document and decision the in-memory backend
     surfaces must also be surfaced by Postgres. A miss is a failure.
   What MAY differ: additional results Postgres ranks in. The two lexical
     rankers are genuinely different algorithms — the in-memory store implements
     BM25, while Postgres FTS uses ts_rank_cd, which is cover-density ranking with
     no IDF and no length normalisation (06-tech-stack.md §3 says so, and names
     pg_textsearch as the Phase-2 path to real BM25). Demanding byte-identical
     ranking from two different ranking functions would be a test that asserts a
     falsehood, so this asserts the property that actually matters: nothing is
     lost.""")
    divergences: list[str] = []

    for person, question in CASES:
        m_state = run_query(question, person, mem_store, llm)
        p_state = run_query(question, person, pg_store, llm)

        tag = f"{person} :: {question[:42]}"
        compare(f"{tag} | intent", m_state.spec.intent, p_state.spec.intent)
        compare(f"{tag} | abstained", m_state.abstained, p_state.abstained)
        compare(f"{tag} | confidence", m_state.confidence, p_state.confidence)

        m_decs = {d["decision_id"] for d in m_state.decisions}
        p_decs = {d["decision_id"] for d in p_state.decisions}
        check(
            f"{tag} | no decision lost",
            m_decs <= p_decs,
            "" if m_decs <= p_decs else f"postgres missing {sorted(m_decs - p_decs)}",
        )

        m_docs = {c.doc_id for c in m_state.citations}
        p_docs = {c.doc_id for c in p_state.citations}
        check(
            f"{tag} | no document lost",
            m_docs <= p_docs,
            "" if m_docs <= p_docs else f"postgres missing {sorted(m_docs - p_docs)}",
        )

        extra_docs, extra_decs = sorted(p_docs - m_docs), sorted(p_decs - m_decs)
        if extra_docs or extra_decs:
            divergences.append(
                f"{tag}\n         extra documents: {extra_docs or '-'}"
                f"   extra decisions: {extra_decs or '-'}"
            )

    if divergences:
        print("\n   RANKING DIVERGENCE (reported, not a failure — see note above):")
        for d in divergences:
            print(f"     {d}")

    print("\n3. THE PERMISSION BOUNDARY, IN BOTH BACKENDS")
    restricted_q = "What is our contribution margin floor and brand wind-down criteria?"
    for store_name, store in (("memory", mem_store), ("postgres", pg_store)):
        dev = run_query(restricted_q, "p_dev", store, llm)
        vik = run_query(restricted_q, "p_vikram", store, llm)
        dev_docs = {c.doc_id for c in dev.citations}
        vik_docs = {c.doc_id for c in vik.citations}
        check(f"{store_name}: doc_009 invisible to Dev Sharma", "doc_009" not in dev_docs)
        check(
            f"{store_name}: NEGATIVE CONTROL — doc_009 visible to Vikram Nair",
            "doc_009" in vik_docs,
            "without this the check above passes vacuously",
        )

    print()
    print("=" * W)
    if failures:
        print(f"  VERDICT: FAIL — {len(failures)} difference(s) between backends")
        for f in failures:
            print(f"    - {f}")
    else:
        print("  VERDICT: PASS — the backends are interchangeable")
    print("=" * W)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
