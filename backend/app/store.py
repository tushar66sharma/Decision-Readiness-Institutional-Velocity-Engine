"""Knowledge store — one protocol, two implementations.

    InMemoryStore  — loads the synthetic corpus, runs the SAME deterministic
                     permission / temporal / fusion logic. No infrastructure.
    PostgresStore  — PostgreSQL 18 + pgvector. The production path.

The point of the seam is that the agent state machine, permission enforcement,
temporal resolution and rank fusion are IDENTICAL across both. Only the physical
retrieval differs. That makes the in-memory path a genuine test of the system's
reasoning rather than a mock of it, and it means the same test suite runs against
both.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Protocol, Sequence

from .retrieval.embeddings import EmbeddingProvider, get_embedder
from .retrieval.fusion import BM25, cosine, rrf_fuse, tokenize
from .security.permissions import can_read
from .temporal import TemporalRecord


def _parse_dt(value: str | None) -> datetime | None:
    if value is None:
        return None
    return datetime.fromisoformat(value)


UTC_MIN = datetime.min.replace(tzinfo=timezone.utc)


@dataclass
class EvidenceUnit:
    """A citable chunk. ACL groups are PROJECTED from the parent document —
    the step most home-grown RAG systems omit, which is where they leak."""

    id: str
    doc_id: str
    doc_title: str
    content: str
    brand: str | None
    domain: str | None
    source_type: str
    occurred_on: datetime | None
    acl_groups: list[str]
    sensitivity: str
    char_start: int = 0
    char_end: int = 0
    embedding: list[float] = field(default_factory=list)


class Store(Protocol):
    """The full surface the agent graph and API depend on.

    This protocol previously declared three methods while the agent graph called
    nine and the API reached into two backend-specific attributes on top of that.
    An interface that understates its own surface is not a seam — the second
    implementation discovers the real contract by crashing. It is now complete,
    and `PostgresStore` was written against it rather than against InMemoryStore.
    """

    # retrieval
    def evidence_search(
        self, query: str, scope: frozenset[str], limit: int = 20, **kw: Any
    ) -> list[tuple[EvidenceUnit, float]]: ...

    # permission-scoped reads
    def decisions(self, scope: frozenset[str]) -> list[dict]: ...

    def learnings(self, scope: frozenset[str]) -> list[dict]: ...

    # temporal + lineage
    def temporal_records(self) -> list[TemporalRecord]: ...

    def citations(self) -> dict[str, list[str]]: ...

    def decision_by_id(self, decision_id: str) -> dict | None: ...

    # abstention signal
    def query_term_coverage(self, query: str) -> tuple[int, int]: ...

    # presentation
    def people_list(self) -> list[dict]: ...

    def stats(self) -> dict[str, int]: ...

    # identity resolution — read as attributes by the graph
    people: dict[str, dict]
    brands: dict[str, dict]
    group_members: dict[str, list[str]]


class InMemoryStore:
    """Reference implementation over the synthetic corpus."""

    FRONTMATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)

    def __init__(
        self,
        data_dir: Path,
        embedder: EmbeddingProvider | None = None,
        chunk_chars: int = 900,
        chunk_overlap: int = 150,
    ) -> None:
        self.data_dir = Path(data_dir)
        self.embedder = embedder or get_embedder("hashing")
        self.chunk_chars = chunk_chars
        self.chunk_overlap = chunk_overlap

        self.seed: dict = json.loads((self.data_dir / "seed.json").read_text("utf-8"))
        self.decision_data: dict = json.loads(
            (self.data_dir / "decisions.json").read_text("utf-8")
        )

        self.group_members: dict[str, list[str]] = {
            g["group_id"]: g["members"] for g in self.seed["groups"]
        }
        self.people: dict[str, dict] = {p["person_id"]: p for p in self.seed["people"]}
        self.brands: dict[str, dict] = {b["brand_id"]: b for b in self.seed["brands"]}

        self.evidence: list[EvidenceUnit] = []
        self._bm25 = BM25()
        self._vocab: set[str] | None = None  # lazily built by query_term_coverage
        self._load_corpus()

    # ---------------- ingestion ----------------

    def _parse_frontmatter(self, text: str) -> tuple[dict, str]:
        """Minimal YAML-subset frontmatter parser.

        Deliberately not a YAML dependency: the corpus format is fixed and known, and
        a real ingestion pipeline would use Unstructured (Apache-2.0) rather than
        anything hand-rolled. This exists to load fixtures, not to be a parser.
        """
        m = self.FRONTMATTER.match(text)
        if not m:
            return {}, text
        meta: dict = {}
        for line in m.group(1).splitlines():
            if not line.strip() or line.lstrip().startswith("#") or ":" not in line:
                continue
            key, _, raw = line.partition(":")
            key, raw = key.strip(), raw.strip()
            if raw.startswith("[") and raw.endswith("]"):
                inner = raw[1:-1].strip()
                meta[key] = [
                    v.strip().strip('"').strip("'") for v in inner.split(",") if v.strip()
                ]
            elif raw in ("null", "~", ""):
                meta[key] = None
            elif raw in ("true", "false"):
                meta[key] = raw == "true"
            else:
                meta[key] = raw.strip('"').strip("'")
        return meta, text[m.end() :]

    def _chunk(self, body: str) -> list[tuple[str, int, int]]:
        """Character-window chunking with overlap, snapped to paragraph boundaries
        where possible so citations land on coherent passages."""
        chunks: list[tuple[str, int, int]] = []
        pos = 0
        n = len(body)
        while pos < n:
            end = min(pos + self.chunk_chars, n)
            if end < n:
                brk = body.rfind("\n\n", pos + int(self.chunk_chars * 0.5), end)
                if brk > pos:
                    end = brk
            piece = body[pos:end].strip()
            if piece:
                chunks.append((piece, pos, end))
            if end >= n:
                break
            pos = max(end - self.chunk_overlap, pos + 1)
        return chunks

    def _load_corpus(self) -> None:
        corpus_dir = self.data_dir / "corpus"
        for path in sorted(corpus_dir.glob("*.md")):
            raw = path.read_text("utf-8")
            meta, body = self._parse_frontmatter(raw)

            acl = meta.get("acl_groups") or []
            if not acl:
                # FAIL CLOSED. A document whose ACL cannot be resolved is not
                # indexed. Mirrors Elastic's documented default where an empty
                # access-control field makes a document invisible, not public.
                continue

            occurred = None
            if meta.get("occurred_on"):
                try:
                    occurred = datetime.fromisoformat(
                        str(meta["occurred_on"])
                    ).replace(tzinfo=timezone.utc)
                except ValueError:
                    occurred = None

            for i, (piece, cs, ce) in enumerate(self._chunk(body)):
                unit = EvidenceUnit(
                    id=f"{meta.get('doc_id', path.stem)}#c{i}",
                    doc_id=str(meta.get("doc_id", path.stem)),
                    doc_title=str(meta.get("title", path.stem)),
                    content=piece,
                    brand=meta.get("brand"),
                    domain=meta.get("domain"),
                    source_type=str(meta.get("source_type", "unknown")),
                    occurred_on=occurred,
                    # ACLs projected onto EVERY chunk — see 03-system-architecture.md §6
                    acl_groups=list(acl),
                    sensitivity=str(meta.get("sensitivity", "brand_confidential")),
                    char_start=cs,
                    char_end=ce,
                    embedding=self.embedder.embed(f"{meta.get('title','')}\n{piece}"),
                )
                self.evidence.append(unit)
                self._bm25.add(unit.id, f"{unit.doc_title}\n{piece}")

    # ---------------- retrieval ----------------

    def evidence_search(
        self,
        query: str,
        scope: frozenset[str],
        limit: int = 20,
        brand: str | None = None,
        domain: str | None = None,
        as_of: datetime | None = None,
        rrf_k: int = 60,
        w_lexical: float = 1.0,
        w_dense: float = 1.0,
        candidate_k: int = 60,
    ) -> list[tuple[EvidenceUnit, float]]:
        """Hybrid retrieval with permission and temporal predicates applied BEFORE
        fusion — never after.

        Post-filtering a top-k set is the mistake that both leaks (via result counts)
        and silently destroys recall. In the Postgres path these same predicates live
        inside each retriever's SQL.
        """
        by_id = {u.id: u for u in self.evidence}

        def eligible(u: EvidenceUnit) -> bool:
            if not can_read(u.acl_groups, scope):
                return False
            if brand and u.brand not in (brand, None):
                return False
            if domain and u.domain != domain:
                return False
            if as_of and u.occurred_on and u.occurred_on > as_of:
                return False  # do not leak the future into an as-of query
            return True

        allowed = {u.id for u in self.evidence if eligible(u)}
        if not allowed:
            return []

        lexical_ranked = [
            doc_id
            for doc_id, _ in self._bm25.search(query, limit=candidate_k * 3)
            if doc_id in allowed
        ][:candidate_k]

        qvec = self.embedder.embed(query)
        dense_scored = [
            (uid, cosine(qvec, by_id[uid].embedding)) for uid in allowed
        ]
        dense_scored.sort(key=lambda kv: (-kv[1], kv[0]))
        dense_ranked = [uid for uid, s in dense_scored[:candidate_k] if s > 0]

        fused = rrf_fuse(
            {"lexical": lexical_ranked, "dense": dense_ranked},
            weights={"lexical": w_lexical, "dense": w_dense},
            k=rrf_k,
        )
        return [(by_id[doc_id], score) for doc_id, score in fused[:limit]]

    # ---------------- decisions ----------------

    def decisions(self, scope: frozenset[str]) -> list[dict]:
        return [
            d
            for d in self.decision_data["decisions"]
            if can_read(d.get("acl_groups") or [], scope)
        ]

    def all_decisions_unfiltered(self) -> list[dict]:
        """Used only by invariant checks and by the permission test as a control.
        Never reachable from a request path."""
        return list(self.decision_data["decisions"])

    def learnings(self, scope: frozenset[str]) -> list[dict]:
        return [
            g
            for g in self.decision_data["generalized_learnings"]
            if can_read(g.get("acl_groups") or [], scope)
        ]

    def temporal_records(self) -> list[TemporalRecord]:
        out: list[TemporalRecord] = []
        for d in self.decision_data["decisions"]:
            out.append(
                TemporalRecord(
                    decision_id=d["decision_id"],
                    scope_key=f"{d.get('brand_id') or 'portfolio'}:{d['domain']}",
                    valid_from=_parse_dt(d["valid_from"]) or UTC_MIN,
                    valid_until=_parse_dt(d.get("valid_until")),
                    recorded_at=_parse_dt(d["recorded_at"]) or UTC_MIN,
                    recorded_until=_parse_dt(d.get("recorded_until")),
                    supersedes=tuple(d.get("supersedes") or ()),
                    superseded_by=d.get("superseded_by"),
                    status=d.get("status", "active"),
                )
            )
        return out

    def citations(self) -> dict[str, list[str]]:
        """decision_id -> the decision ids it relied on (PROV-O wasDerivedFrom).

        Used for stale-basis detection.

        This was originally special-cased in Python for dec_005, which meant the
        Postgres backend — which seeds lineage edges from the data — silently failed
        to detect the same contradiction. Citations are now purely data-driven, so
        both backends see identical lineage.
        """
        out: dict[str, list[str]] = {}
        for d in self.decision_data["decisions"]:
            cited = list(d.get("informed_by") or [])
            if cited:
                out[d["decision_id"]] = cited
        return out

    def query_term_coverage(self, query: str) -> tuple[int, int]:
        """How many of the query's content terms exist anywhere in the corpus.

        This is the abstention signal, and it is deliberately a *vocabulary* test
        rather than a score threshold. Fused scores are not calibrated — dense
        retrieval always returns some cosine similarity, so any score floor is an
        arbitrary constant that will be wrong on the next corpus.

        "Does the organization have any memory of these words at all?" is a question
        with a defensible answer, and it degrades gracefully: a query about a topic
        Think9 has genuinely never discussed returns (0, n), and we abstain.

        Returns (matched_terms, total_content_terms).
        """
        if self._vocab is None:
            vocab: set[str] = set()
            for unit in self.evidence:
                vocab.update(tokenize(f"{unit.doc_title} {unit.content}"))
            for d in self.decision_data["decisions"]:
                vocab.update(
                    tokenize(f"{d['title']} {d['decision']} {d['rationale']} {d.get('problem','')}")
                )
            for g in self.decision_data["generalized_learnings"]:
                vocab.update(tokenize(f"{g['title']} {g['pattern']}"))
            self._vocab = vocab

        terms = set(tokenize(query))
        if not terms:
            return (0, 0)
        return (len(terms & self._vocab), len(terms))

    def decision_by_id(self, decision_id: str) -> dict | None:
        for d in self.decision_data["decisions"]:
            if d["decision_id"] == decision_id:
                return d
        return None

    # ---------------- presentation-layer accessors ----------------
    # These exist so the API layer never reaches into a backend's internal data
    # structures. `store.seed["people"]` and `store.decision_data["decisions"]`
    # were being read directly from main.py, which is InMemoryStore-shaped and has
    # no meaning for a SQL-backed store. Both stores answer these instead.

    def people_list(self) -> list[dict]:
        return list(self.seed["people"])

    def stats(self) -> dict[str, int]:
        return {
            "evidence_units": len(self.evidence),
            "decisions": len(self.decision_data["decisions"]),
        }


# ---------------------------------------------------------------------------
# PostgreSQL 18 + pgvector
# ---------------------------------------------------------------------------


def _iso(value: Any) -> Any:
    """Dates and timestamps leave this store as ISO strings.

    The in-memory store's decisions come from JSON, so every temporal field is
    already a string, and both the agent graph and the JSON response layer are
    written against that. Returning `datetime`/`date` objects here would make the
    two backends differ in type while agreeing in value — the subtlest possible
    way for a second implementation to be wrong.
    """
    if isinstance(value, datetime):
        return value.isoformat()
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return value


def _range_bounds(rng: Any) -> tuple[str | None, str | None]:
    """Decompose a psycopg Range into the (from, until) pair the rest of the
    system speaks. Unbounded lower/upper come back as None, matching the JSON
    corpus where an open-ended decision simply omits `valid_until`."""
    if rng is None:
        return None, None
    lower = getattr(rng, "lower", None)
    upper = getattr(rng, "upper", None)
    return (_iso(lower) if lower is not None else None,
            _iso(upper) if upper is not None else None)


class PostgresStore:
    """PostgreSQL 18 + pgvector implementation of the same `Store` protocol.

    Two properties matter more than the SQL:

    1. **Permission is a predicate, not a filter.** `acl_groups && %(scope)s`
       appears inside every statement that can return a row. There is no code path
       here that fetches rows and then removes some — which is the shape that leaks
       via result counts even when the rows themselves are withheld.

    2. **Temporal integrity is the database's job.** The in-memory store trusts
       `decisions.json` not to contain two overlapping active decisions for one
       scope. Here that is `EXCLUDE USING GIST (... WITHOUT OVERLAPS)` and the
       insert is refused. This class does not re-check it, deliberately: the point
       of the constraint is that application code does not have to.

    Connection handling: one connection per operation. `psycopg_pool` is not a
    declared dependency of the prototype, and FastAPI runs sync endpoints in a
    threadpool, so sharing a single connection would be a data race. Pooling is
    the production path (see 06-tech-stack.md); per-operation connect costs a few
    milliseconds and is correct, which is the right trade for a prototype.
    """

    def __init__(
        self,
        dsn: str,
        embedder: EmbeddingProvider | None = None,
    ) -> None:
        import psycopg  # imported lazily: the memory backend must not need it
        from pgvector.psycopg import register_vector

        self._psycopg = psycopg
        self._register_vector = register_vector
        self.dsn = dsn
        self.embedder = embedder or get_embedder("hashing")
        self._vocab: set[str] | None = None

        # Small, bounded reference data. Loaded once — these are identity and
        # brand tables, not corpus, and the graph reads them as plain dicts.
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT person_id, name, role, scope FROM person ORDER BY person_id")
            self.people = {
                r[0]: {"person_id": r[0], "name": r[1], "role": r[2], "scope": r[3]}
                for r in cur.fetchall()
            }
            cur.execute(
                "SELECT brand_id, name, category, channel, price_tier, launched "
                "FROM brand ORDER BY brand_id"
            )
            self.brands = {
                r[0]: {
                    "brand_id": r[0], "name": r[1], "category": r[2],
                    "channel": r[3], "price_tier": r[4], "launched": _iso(r[5]),
                }
                for r in cur.fetchall()
            }
            cur.execute("SELECT group_id, person_id FROM group_member ORDER BY group_id")
            gm: dict[str, list[str]] = {}
            for gid, pid in cur.fetchall():
                gm.setdefault(gid, []).append(pid)
            self.group_members = gm

    # The corpus is authored in IST and `timestamptz` normalises to UTC on write,
    # discarding the original offset. Without this the two backends agree on the
    # instant and disagree on the rendered date: 2024-11-15T00:00:00+05:30 comes
    # back as 2024-11-14T18:30:00+00:00, and a decision card reads 14 November
    # instead of 15. Same moment, wrong day on screen. Pinning the session zone
    # makes the two backends render identically.
    SESSION_TZ = "Asia/Kolkata"

    def _connect(self):
        conn = self._psycopg.connect(self.dsn)
        self._register_vector(conn)
        conn.execute(f"SET TIME ZONE '{self.SESSION_TZ}'")
        return conn

    # ---------------- retrieval ----------------

    def evidence_search(
        self,
        query: str,
        scope: frozenset[str],
        limit: int = 20,
        brand: str | None = None,
        domain: str | None = None,
        as_of: datetime | None = None,
        rrf_k: int = 60,
        w_lexical: float = 1.0,
        w_dense: float = 1.0,
        candidate_k: int = 60,
    ) -> list[tuple[EvidenceUnit, float]]:
        """Hybrid retrieval via the `hybrid_search()` SQL function.

        Fusion happens in SQL, so the ranked candidate sets never leave the
        database unfiltered. `domain` is applied here rather than in the function
        because the function's signature is fixed by the schema; it is an advisory
        narrowing, and demoting it to advisory was a deliberate fix — a hard domain
        filter silently emptied cross-domain answers.
        """
        if not scope:
            return []

        qvec = self.embedder.embed(query)
        with self._connect() as conn:
            cur = conn.cursor()
            # pgvector's filtered-ANN trap: with the default ef_search of 40 a
            # selective predicate can return almost nothing. Raise it per session
            # and let the scan iterate.
            cur.execute("SET LOCAL hnsw.ef_search = 100")
            cur.execute("SET LOCAL hnsw.iterative_scan = relaxed_order")
            cur.execute(
                """
                SELECT e.evidence_id, e.doc_id, d.title, e.content, e.brand_id,
                       e.domain, d.source_type, e.occurred_on, e.acl_groups,
                       d.sensitivity, e.char_start, e.char_end, h.score
                FROM hybrid_search(
                        %(q)s::text, %(qvec)s::vector, %(scope)s::text[],
                        %(brand)s::text, %(as_of)s::date, %(limit)s::int,
                        %(rrf_k)s::int, %(wl)s::real, %(wd)s::real, %(cand)s::int
                     ) h
                JOIN evidence_unit e USING (evidence_id)
                JOIN document d ON d.doc_id = e.doc_id
                ORDER BY h.score DESC
                """,
                {
                    "q": query, "qvec": qvec, "scope": sorted(scope),
                    "brand": brand,
                    "as_of": as_of.date() if isinstance(as_of, datetime) else as_of,
                    "limit": limit, "rrf_k": rrf_k,
                    "wl": w_lexical, "wd": w_dense, "cand": candidate_k,
                },
            )
            rows = cur.fetchall()

        out: list[tuple[EvidenceUnit, float]] = []
        for r in rows:
            if domain and r[5] != domain:
                continue
            out.append(
                (
                    EvidenceUnit(
                        id=r[0], doc_id=r[1], doc_title=r[2], content=r[3],
                        brand=r[4], domain=r[5], source_type=r[6],
                        occurred_on=_parse_dt(_iso(r[7])) if r[7] else None,
                        acl_groups=list(r[8]), sensitivity=r[9],
                        char_start=r[10], char_end=r[11],
                    ),
                    float(r[12]),
                )
            )
        return out

    # ---------------- decisions ----------------

    _DECISION_COLUMNS = """
        d.decision_id, d.brand_id, d.domain, d.title, d.problem, d.decision,
        d.rationale, d.alternatives, d.assumptions, d.participants, d.approver_id,
        d.decided_on, d.valid_range, d.recorded_range, d.status::text, d.confidence,
        d.expected_outcome, d.actual_outcome, d.superseded_by, d.sensitivity,
        d.acl_groups
    """

    def _row_to_decision(self, r: Sequence[Any], conn: Any) -> dict:
        """Rebuild the exact dict shape the in-memory store yields.

        `supersedes`, `informed_by` and `source_documents` are edges in
        `decision_lineage` / `decision_evidence` rather than columns, so they are
        resolved here. Keeping the shape identical is what lets the agent graph,
        the serialiser and the whole test suite run unchanged against either
        backend.
        """
        did = r[0]
        cur = conn.cursor()
        cur.execute(
            "SELECT to_decision, relation FROM decision_lineage WHERE from_decision=%s",
            (did,),
        )
        edges = cur.fetchall()
        cur.execute(
            "SELECT DISTINCT e.doc_id FROM decision_evidence de "
            "JOIN evidence_unit e USING (evidence_id) WHERE de.decision_id=%s "
            "ORDER BY e.doc_id",
            (did,),
        )
        source_docs = [x[0] for x in cur.fetchall()]

        valid_from, valid_until = _range_bounds(r[12])
        recorded_at, recorded_until = _range_bounds(r[13])

        return {
            "decision_id": did,
            "brand_id": r[1],
            "domain": r[2],
            "title": r[3],
            "problem": r[4],
            "decision": r[5],
            "rationale": r[6],
            "alternatives": r[7] or [],
            "assumptions": r[8] or [],
            "participants": list(r[9] or []),
            "approver_id": r[10],
            "decided_on": _iso(r[11]),
            "valid_from": valid_from,
            "valid_until": valid_until,
            "recorded_at": recorded_at,
            "recorded_until": recorded_until,
            "status": r[14],
            "confidence": r[15],
            "expected_outcome": r[16],
            "actual_outcome": r[17],
            "superseded_by": r[18],
            "sensitivity": r[19],
            "acl_groups": list(r[20] or []),
            "supersedes": [e[0] for e in edges if e[1] == "wasRevisionOf"],
            "informed_by": [e[0] for e in edges if e[1] == "wasDerivedFrom"],
            "source_documents": source_docs,
        }

    def decisions(self, scope: frozenset[str]) -> list[dict]:
        if not scope:
            return []
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute(
                f"SELECT {self._DECISION_COLUMNS} FROM decision d "
                "WHERE d.acl_groups && %s::text[] ORDER BY d.decision_id",
                (sorted(scope),),
            )
            rows = cur.fetchall()
            return [self._row_to_decision(r, conn) for r in rows]

    def all_decisions_unfiltered(self) -> list[dict]:
        """Invariant checks and the permission negative control only.
        Never reachable from a request path — same contract as the memory store."""
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute(
                f"SELECT {self._DECISION_COLUMNS} FROM decision d ORDER BY d.decision_id"
            )
            return [self._row_to_decision(r, conn) for r in cur.fetchall()]

    def decision_by_id(self, decision_id: str) -> dict | None:
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute(
                f"SELECT {self._DECISION_COLUMNS} FROM decision d WHERE d.decision_id=%s",
                (decision_id,),
            )
            row = cur.fetchone()
            return self._row_to_decision(row, conn) if row else None

    def learnings(self, scope: frozenset[str]) -> list[dict]:
        if not scope:
            return []
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT learning_id, title, pattern, conditions_held, "
                "conditions_may_not_hold, what_did_not_transfer, evidence_strength, "
                "evidence_note, ratified_by, ratified_on, source_brand_redacted, "
                "acl_groups FROM generalized_learning "
                "WHERE acl_groups && %s::text[] ORDER BY learning_id",
                (sorted(scope),),
            )
            rows = cur.fetchall()
            cur.execute(
                "SELECT learning_id, decision_id FROM learning_source ORDER BY learning_id"
            )
            sources: dict[str, list[str]] = {}
            for lid, did in cur.fetchall():
                sources.setdefault(lid, []).append(did)

        # Key names mirror the JSON corpus exactly, including the awkward ones.
        # Renaming them here would be tidier and would silently break the graph.
        return [
            {
                "learning_id": r[0],
                "title": r[1],
                "pattern": r[2],
                "conditions_under_which_it_held": r[3] or [],
                "conditions_under_which_it_may_not_hold": r[4] or [],
                "what_did_NOT_transfer": r[5],
                "evidence_strength": r[6],
                "evidence_note": r[7],
                "ratified_by": r[8],
                "ratified_on": _iso(r[9]),
                "source_brand_redacted": r[10],
                "acl_groups": list(r[11] or []),
                "derived_from_decisions": sources.get(r[0], []),
            }
            for r in rows
        ]

    # ---------------- temporal + lineage ----------------

    def temporal_records(self) -> list[TemporalRecord]:
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT d.decision_id, d.scope_key, d.valid_range, d.recorded_range, "
                "d.status::text, d.superseded_by, "
                "ARRAY(SELECT to_decision FROM decision_lineage l "
                "      WHERE l.from_decision = d.decision_id "
                "        AND l.relation = 'wasRevisionOf') "
                "FROM decision d ORDER BY d.decision_id"
            )
            rows = cur.fetchall()

        out: list[TemporalRecord] = []
        for r in rows:
            valid_from, valid_until = _range_bounds(r[2])
            recorded_at, recorded_until = _range_bounds(r[3])
            out.append(
                TemporalRecord(
                    decision_id=r[0],
                    scope_key=r[1],
                    valid_from=_parse_dt(valid_from) or UTC_MIN,
                    valid_until=_parse_dt(valid_until),
                    recorded_at=_parse_dt(recorded_at) or UTC_MIN,
                    recorded_until=_parse_dt(recorded_until),
                    supersedes=tuple(r[6] or ()),
                    superseded_by=r[5],
                    status=r[4],
                )
            )
        return out

    def citations(self) -> dict[str, list[str]]:
        """decision_id -> the decisions it relied on (PROV-O wasDerivedFrom).

        Read from lineage edges, which is the same source `seed_pg.py` writes them
        from. The in-memory store derives this from `informed_by` in the JSON — one
        fact, two projections, so stale-basis detection cannot differ between the
        backends. It previously did, because one side had it hardcoded.
        """
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT from_decision, to_decision FROM decision_lineage "
                "WHERE relation = 'wasDerivedFrom' ORDER BY from_decision, to_decision"
            )
            out: dict[str, list[str]] = {}
            for frm, to in cur.fetchall():
                out.setdefault(frm, []).append(to)
            return out

    # ---------------- abstention ----------------

    def query_term_coverage(self, query: str) -> tuple[int, int]:
        """Vocabulary test, identical in intent to the in-memory implementation:
        does the organization have any memory of these words at all?

        Built from the same three text surfaces — evidence, decisions, learnings —
        and cached, because it is a corpus-level property rather than a per-query
        one. Deliberately NOT a score threshold; fused scores are uncalibrated.
        """
        if self._vocab is None:
            vocab: set[str] = set()
            with self._connect() as conn:
                cur = conn.cursor()
                cur.execute(
                    "SELECT d.title, e.content FROM evidence_unit e "
                    "JOIN document d ON d.doc_id = e.doc_id"
                )
                for title, content in cur.fetchall():
                    vocab.update(tokenize(f"{title} {content}"))
                cur.execute(
                    "SELECT title, decision, rationale, coalesce(problem,'') FROM decision"
                )
                for row in cur.fetchall():
                    vocab.update(tokenize(" ".join(row)))
                cur.execute("SELECT title, pattern FROM generalized_learning")
                for title, pattern in cur.fetchall():
                    vocab.update(tokenize(f"{title} {pattern}"))
            self._vocab = vocab

        terms = set(tokenize(query))
        if not terms:
            return (0, 0)
        return (len(terms & self._vocab), len(terms))

    # ---------------- presentation ----------------

    def people_list(self) -> list[dict]:
        return [self.people[k] for k in sorted(self.people)]

    def stats(self) -> dict[str, int]:
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT count(*) FROM evidence_unit")
            units = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM decision")
            decs = cur.fetchone()[0]
        return {"evidence_units": units, "decisions": decs}


def get_store(
    backend: str | None = None,
    data_dir: Path | None = None,
    dsn: str | None = None,
) -> Store:
    """Backend selection, from configuration — the one place that knows both exist.

    STORE_BACKEND=memory   (default) in-process store over the synthetic corpus
    STORE_BACKEND=postgres PostgreSQL 18 + pgvector

    Failure is loud. An unreachable database must not silently fall back to the
    in-memory store: the two have identical behaviour and different security
    substrates, so a silent downgrade would be invisible in exactly the situation
    where it matters most.
    """
    import os

    backend = (backend or os.getenv("STORE_BACKEND", "memory")).strip().lower()
    if backend == "memory":
        return InMemoryStore(data_dir or Path(__file__).resolve().parents[2] / "data")
    if backend == "postgres":
        resolved = dsn or os.getenv("DATABASE_URL")
        if not resolved:
            raise RuntimeError(
                "STORE_BACKEND=postgres requires DATABASE_URL to be set."
            )
        return PostgresStore(resolved)
    raise ValueError(f"Unknown STORE_BACKEND {backend!r}; expected 'memory' or 'postgres'")
