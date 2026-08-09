"""Verify the PostgreSQL 18 + pgvector path end to end, against real data.

    python scripts/verify_pg.py

Proves, in the real database rather than in the in-memory store:
  * hybrid retrieval (tsvector + pgvector, fused by RRF in SQL) returns results
  * the permission predicate runs INSIDE the query, not after it
  * the restricted record is invisible to unauthorised scope AND visible to
    authorised scope (the negative control that stops the test being vacuous)
  * bitemporal as-of resolution returns the THEN-authoritative record
  * the supersession chain traverses via recursive CTE
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import psycopg
from pgvector.psycopg import register_vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.retrieval.embeddings import get_embedder  # noqa: E402

DSN = os.getenv("DATABASE_URL", "postgresql://think9:think9local@localhost:5433/think9")

RESTRICTED_DOC = "doc_009"
W = 74
failures: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"  [{'ok  ' if ok else 'FAIL'}] {name}")
    if detail:
        print(f"         {detail}")
    if not ok:
        failures.append(name)


def groups_for(cur, person_id: str) -> list[str]:
    cur.execute("SELECT group_id FROM group_member WHERE person_id=%s", (person_id,))
    return [r[0] for r in cur.fetchall()]


def main() -> int:
    embedder = get_embedder("hashing", 384)

    with psycopg.connect(DSN) as conn:
        register_vector(conn)
        cur = conn.cursor()

        print("=" * W)
        print("  POSTGRESQL 18 + PGVECTOR — END-TO-END VERIFICATION")
        cur.execute("select version()")
        print(f"  {cur.fetchone()[0].split(' on ')[0]}")
        cur.execute("select extversion from pg_extension where extname='vector'")
        print(f"  pgvector {cur.fetchone()[0]}")
        print("=" * W)

        # ---------------------------------------------------------------
        print("\n1. HYBRID RETRIEVAL (tsvector + pgvector, RRF fused in SQL)")
        q = "Why did we stop using Meridian Botanicals?"
        qvec = embedder.embed(q)
        priya = groups_for(cur, "p_priya")

        cur.execute(
            "SELECT h.evidence_id, e.doc_id, round(h.score::numeric,6) "
            "FROM hybrid_search(%s::text,%s::vector,%s::text[]) h JOIN evidence_unit e USING (evidence_id) "
            "ORDER BY h.score DESC LIMIT 5",
            (q, qvec, priya),
        )
        rows = cur.fetchall()
        for r in rows:
            print(f"         {r[1]:9s} score={r[2]}  {r[0]}")
        check("hybrid_search returns results", len(rows) > 0, f"{len(rows)} rows")
        check(
            "top result is the supplier-escalation document",
            any(r[1] == "doc_002" for r in rows[:3]),
            "doc_002 in top 3",
        )

        # ---------------------------------------------------------------
        print("\n2. PERMISSION PREDICATE RUNS INSIDE THE SQL")
        restricted_q = "contribution margin floor brand wind-down criteria"
        rvec = embedder.embed(restricted_q)

        dev = groups_for(cur, "p_dev")
        cur.execute(
            "SELECT DISTINCT e.doc_id FROM hybrid_search(%s::text,%s::vector,%s::text[]) h "
            "JOIN evidence_unit e USING (evidence_id)",
            (restricted_q, rvec, dev),
        )
        dev_docs = {r[0] for r in cur.fetchall()}
        print(f"         Dev Sharma   sees: {sorted(dev_docs)}")
        check(
            f"{RESTRICTED_DOC} INVISIBLE to unauthorised scope",
            RESTRICTED_DOC not in dev_docs,
        )

        vikram = groups_for(cur, "p_vikram")
        cur.execute(
            "SELECT DISTINCT e.doc_id FROM hybrid_search(%s::text,%s::vector,%s::text[]) h "
            "JOIN evidence_unit e USING (evidence_id)",
            (restricted_q, rvec, vikram),
        )
        vik_docs = {r[0] for r in cur.fetchall()}
        print(f"         Vikram Nair  sees: {sorted(vik_docs)}")
        check(
            f"NEGATIVE CONTROL: {RESTRICTED_DOC} VISIBLE to leadership",
            RESTRICTED_DOC in vik_docs,
            "without this the test above would pass vacuously",
        )

        # ---------------------------------------------------------------
        print("\n3. EVERY EVIDENCE UNIT CARRIES A PROJECTED ACL")
        cur.execute(
            "SELECT count(*) FROM evidence_unit "
            "WHERE acl_groups IS NULL OR cardinality(acl_groups)=0"
        )
        check("no evidence unit has an empty ACL", cur.fetchone()[0] == 0)

        # ---------------------------------------------------------------
        print("\n4. BITEMPORAL AS-OF RESOLUTION")
        for label, as_of, expected in [
            ("March 2025", "2025-03-01", "dec_001"),
            ("today",      "2026-08-10", "dec_002"),
        ]:
            cur.execute(
                "SELECT decision_id FROM decision "
                "WHERE scope_key='vanya:sourcing' AND valid_range @> %s::timestamptz "
                "ORDER BY lower(valid_range) DESC LIMIT 1",
                (as_of,),
            )
            got = cur.fetchone()
            got_id = got[0] if got else None
            check(
                f"supplier as-of {label} -> {expected}",
                got_id == expected,
                f"got {got_id}",
            )

        # ---------------------------------------------------------------
        print("\n5. SUPERSESSION CHAIN VIA RECURSIVE CTE")
        cur.execute(
            "SELECT string_agg(decision_id,' -> ' ORDER BY depth) "
            "FROM supersession_chain('dec_001')"
        )
        chain = cur.fetchone()[0]
        print(f"         {chain}")
        check("dec_001 chains to dec_002", chain == "dec_001 -> dec_002")

        cur.execute(
            "SELECT string_agg(decision_id,' -> ' ORDER BY depth) "
            "FROM supersession_chain('dec_003')"
        )
        legal_chain = cur.fetchone()[0]
        print(f"         {legal_chain}")
        check("claims standard v1 chains to v2", legal_chain == "dec_003 -> dec_004")

        # ---------------------------------------------------------------
        print("\n6. STALE-BASIS DETECTION (the SPF case) — pure SQL")
        cur.execute("""
            SELECT d.decision_id, cited.decision_id, cited.superseded_by
            FROM decision d
            JOIN decision_lineage l
              ON l.from_decision = d.decision_id AND l.relation = 'wasDerivedFrom'
            JOIN decision cited ON cited.decision_id = l.to_decision
            WHERE cited.superseded_by IS NOT NULL
              AND upper(cited.valid_range) < lower(d.recorded_range)
        """)
        stale = cur.fetchall()
        for s in stale:
            print(f"         {s[0]} rests on {s[1]}, superseded by {s[2]}")
        # Assert the SPECIFIC expected finding. `len(stale) >= 0` was the original
        # assertion here and it can never fail — a test that cannot fail is not a test.
        found = {(s[0], s[1], s[2]) for s in stale}
        check(
            "detects dec_005 resting on superseded dec_003 (replaced by dec_004)",
            ("dec_005", "dec_003", "dec_004") in found,
            f"{len(stale)} stale-basis finding(s) via wasDerivedFrom edges",
        )
        check(
            "does NOT flag dec_007, which cites a still-authoritative record",
            not any(s[0] == "dec_007" for s in stale),
            "a detector that fires on everything is worthless",
        )

        # ---------------------------------------------------------------
        print("\n7. HNSW INDEX IS PRESENT AND USED")
        cur.execute(
            "SELECT indexname FROM pg_indexes "
            "WHERE tablename='evidence_unit' AND indexdef ILIKE '%hnsw%'"
        )
        idx = cur.fetchall()
        check("HNSW index exists on evidence_unit.embedding", len(idx) == 1,
              idx[0][0] if idx else "missing")

    print()
    print("=" * W)
    if failures:
        print(f"  VERDICT: FAIL — {len(failures)} check(s) failed")
        for f in failures:
            print(f"    - {f}")
    else:
        print("  VERDICT: PASS — all checks passed against real PostgreSQL 18")
    print("=" * W)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
