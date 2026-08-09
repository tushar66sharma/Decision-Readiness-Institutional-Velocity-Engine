"""Load the synthetic corpus into PostgreSQL 18 + pgvector.

    docker compose up -d db
    python scripts/seed_pg.py

Uses the SAME ingestion path as the in-memory store (InMemoryStore parses the corpus,
projects ACLs onto every chunk, and embeds), then writes the result to Postgres. That
is deliberate: it means the two backends cannot silently diverge in how documents are
chunked, how ACLs are projected, or how vectors are produced.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import psycopg
from pgvector.psycopg import register_vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.store import InMemoryStore  # noqa: E402

DSN = os.getenv(
    "DATABASE_URL",
    "postgresql://think9:think9local@localhost:5432/think9",
)


def scope_key(d: dict) -> str:
    return f"{d.get('brand_id') or 'portfolio'}:{d['domain']}"


def tstzrange(lo: str | None, hi: str | None) -> str:
    """Half-open [lo, hi). Half-open is what makes adjacent ranges tile without
    overlapping — which is exactly what the WITHOUT OVERLAPS constraint checks."""
    lo_s = lo or "-infinity"
    hi_s = hi if hi else None
    return f"[{lo_s},{hi_s or ''})"


def main() -> int:
    store = InMemoryStore(ROOT / "data")
    seed = store.seed
    data = store.decision_data

    with psycopg.connect(DSN, autocommit=False) as conn:
        register_vector(conn)
        cur = conn.cursor()

        # Idempotent reseed. TRUNCATE rather than DELETE because the delete trigger
        # deliberately blocks row deletion — the append-only guarantee applies to
        # application writes, and reseeding a dev database is not one.
        cur.execute("""
            TRUNCATE decision_evidence, decision_lineage, learning_source,
                     generalized_learning, evidence_unit, document, decision,
                     agent_run_step, agent_run, audit_log, decision_event,
                     group_member, access_group, person, brand RESTART IDENTITY CASCADE;
        """)

        for p in seed["people"]:
            cur.execute(
                "INSERT INTO person (person_id,name,role,scope) VALUES (%s,%s,%s,%s)",
                (p["person_id"], p["name"], p["role"], p["scope"]),
            )

        for g in seed["groups"]:
            cur.execute(
                "INSERT INTO access_group (group_id,name) VALUES (%s,%s)",
                (g["group_id"], g["name"]),
            )
            for m in g["members"]:
                cur.execute(
                    "INSERT INTO group_member (group_id,person_id) VALUES (%s,%s)",
                    (g["group_id"], m),
                )

        for b in seed["brands"]:
            cur.execute(
                "INSERT INTO brand (brand_id,name,category,channel,price_tier,launched)"
                " VALUES (%s,%s,%s,%s,%s,%s)",
                (b["brand_id"], b["name"], b["category"], b["channel"],
                 b["price_tier"], b["launched"]),
            )

        # Documents, derived from the evidence units the in-memory store already built.
        docs: dict[str, dict] = {}
        for u in store.evidence:
            docs.setdefault(u.doc_id, {
                "title": u.doc_title, "source_type": u.source_type,
                "brand": u.brand, "domain": u.domain,
                "occurred_on": u.occurred_on, "acl": u.acl_groups,
                "sensitivity": u.sensitivity,
            })

        for doc_id, d in docs.items():
            cur.execute(
                "INSERT INTO document (doc_id,title,source_type,source_system,brand_id,"
                "domain,occurred_on,sensitivity,acl_groups) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (doc_id, d["title"], d["source_type"], "synthetic", d["brand"],
                 d["domain"], d["occurred_on"], d["sensitivity"], d["acl"]),
            )

        # Evidence units. ACLs are projected onto EVERY chunk — the step that, if
        # skipped, is where most home-grown RAG systems leak.
        for u in store.evidence:
            cur.execute(
                "INSERT INTO evidence_unit (evidence_id,doc_id,content,char_start,"
                "char_end,brand_id,domain,occurred_on,acl_groups,embedding) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (u.id, u.doc_id, u.content, u.char_start, u.char_end, u.brand,
                 u.domain, u.occurred_on, u.acl_groups, u.embedding),
            )

        # Decisions. Insert non-active first so the WITHOUT OVERLAPS exclusion
        # constraint (which only covers status='active') never sees a transient
        # conflict mid-load.
        decisions = sorted(
            data["decisions"], key=lambda d: (d.get("status") == "active", d["decided_on"])
        )
        for d in decisions:
            cur.execute(
                "INSERT INTO decision (decision_id,brand_id,domain,title,problem,"
                "decision,rationale,alternatives,assumptions,participants,approver_id,"
                "decided_on,valid_range,recorded_range,status,confidence,"
                "expected_outcome,actual_outcome,superseded_by,sensitivity,acl_groups) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (
                    d["decision_id"], d.get("brand_id"), d["domain"], d["title"],
                    d.get("problem"), d["decision"], d["rationale"],
                    json.dumps(d.get("alternatives", [])),
                    json.dumps(d.get("assumptions", [])),
                    d.get("participants", []), d.get("approver_id"), d["decided_on"],
                    tstzrange(d.get("valid_from"), d.get("valid_until")),
                    tstzrange(d.get("recorded_at"), d.get("recorded_until")),
                    d.get("status"), d.get("confidence"),
                    d.get("expected_outcome"), d.get("actual_outcome"),
                    None,  # superseded_by set below, after all rows exist
                    d["sensitivity"], d["acl_groups"],
                ),
            )

        for d in data["decisions"]:
            if d.get("superseded_by"):
                cur.execute(
                    "UPDATE decision SET superseded_by=%s WHERE decision_id=%s",
                    (d["superseded_by"], d["decision_id"]),
                )
            # PROV-O vocabulary: we don't invent supersession terms.
            for prior in d.get("supersedes") or []:
                cur.execute(
                    "INSERT INTO decision_lineage (from_decision,to_decision,relation) "
                    "VALUES (%s,%s,'wasRevisionOf') ON CONFLICT DO NOTHING",
                    (d["decision_id"], prior),
                )
            for src in d.get("informed_by") or []:
                cur.execute(
                    "INSERT INTO decision_lineage (from_decision,to_decision,relation) "
                    "VALUES (%s,%s,'wasDerivedFrom') ON CONFLICT DO NOTHING",
                    (d["decision_id"], src),
                )
            for ev_doc in d.get("source_documents") or []:
                cur.execute(
                    "INSERT INTO decision_evidence (decision_id,evidence_id) "
                    "SELECT %s, evidence_id FROM evidence_unit WHERE doc_id=%s "
                    "ON CONFLICT DO NOTHING",
                    (d["decision_id"], ev_doc),
                )

        for g in data["generalized_learnings"]:
            cur.execute(
                "INSERT INTO generalized_learning (learning_id,title,pattern,"
                "conditions_held,conditions_may_not_hold,what_did_not_transfer,"
                "evidence_strength,evidence_note,ratified_by,ratified_on,"
                "source_brand_redacted,acl_groups) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (
                    g["learning_id"], g["title"], g["pattern"],
                    json.dumps(g["conditions_under_which_it_held"]),
                    json.dumps(g["conditions_under_which_it_may_not_hold"]),
                    # Not every learning records a failed transfer — gl_002 carries
                    # practical_controls_that_followed instead. Optional by design.
                    g.get("what_did_NOT_transfer"), g["evidence_strength"],
                    g["evidence_note"], g["ratified_by"], g["ratified_on"],
                    g["source_brand_redacted"], g["acl_groups"],
                ),
            )
            for src in g["derived_from_decisions"]:
                cur.execute(
                    "INSERT INTO learning_source (learning_id,decision_id) VALUES (%s,%s)",
                    (g["learning_id"], src),
                )

        conn.commit()

        counts = {}
        for t in ("person", "access_group", "brand", "document", "evidence_unit",
                  "decision", "decision_lineage", "generalized_learning"):
            cur.execute(f"SELECT count(*) FROM {t}")
            counts[t] = cur.fetchone()[0]

    print("Seeded PostgreSQL 18 + pgvector")
    for k, v in counts.items():
        print(f"  {k:24s} {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
