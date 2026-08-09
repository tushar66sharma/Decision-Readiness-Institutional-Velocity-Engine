"""Bitemporal reasoning — the differentiator, implemented deterministically.

Two independent time axes, using Fowler's naming because "valid time / transaction
time" was found to confuse non-engineers:

  valid time      ("actual time")  — when the decision GOVERNED the business
  transaction time ("record time") — when Think9 BELIEVED it

Everything in this module is a pure function over plain data. That is deliberate:
temporal correctness is the capability no document-search product has, so it must be
exhaustively testable without a database, a network, or a model.

PostgreSQL 18 enforces valid-time non-overlap natively via WITHOUT OVERLAPS. Postgres
provides NOTHING for transaction time (the PG19 docs state system time "can be emulated
using triggers or external extensions"), so that axis is maintained by us — here and in
the schema's mutation-rejecting trigger.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Iterable, Sequence

# Open-ended ranges use None rather than a sentinel date. A sentinel like 9999-12-31
# silently becomes wrong at comparison boundaries and hides bugs.
Instant = datetime | None


@dataclass(frozen=True)
class TemporalRecord:
    """The temporal facet of a decision record. Deliberately minimal."""

    decision_id: str
    scope_key: str  # (brand, domain) — the thing that must be unique-at-a-time
    valid_from: datetime
    valid_until: Instant = None
    recorded_at: datetime = field(default_factory=lambda: datetime.min)
    recorded_until: Instant = None
    supersedes: tuple[str, ...] = ()
    superseded_by: str | None = None
    status: str = "active"


def _contains(start: datetime, end: Instant, at: datetime) -> bool:
    """Half-open interval [start, end). Half-open is not a style preference — it is
    what makes adjacent ranges tile without overlap or gap."""
    if at < start:
        return False
    if end is None:
        return True
    return at < end


def is_valid_at(record: TemporalRecord, as_of_valid: datetime) -> bool:
    """Did this record govern the business at the given moment?"""
    return _contains(record.valid_from, record.valid_until, as_of_valid)


def was_known_at(record: TemporalRecord, as_of_recorded: datetime) -> bool:
    """Did Think9 believe this at the given moment?

    This is the axis that makes "what did we believe in March?" answerable
    differently from "what was actually true in March, as we now understand it?"
    """
    return _contains(record.recorded_at, record.recorded_until, as_of_recorded)


def resolve_authoritative(
    records: Sequence[TemporalRecord],
    scope_key: str,
    as_of_valid: datetime,
    as_of_recorded: datetime | None = None,
) -> TemporalRecord | None:
    """Return the single authoritative record for a scope at a point in bitemporal space.

    Authoritativeness is DERIVED, never stored. A record is authoritative at
    (V, R) iff:
      - its valid range contains V, and
      - its recorded range contains R, and
      - no successor that supersedes it is itself authoritative at (V, R).

    The third clause is what makes supersession correct rather than merely annotated.
    """
    if as_of_recorded is None:
        as_of_recorded = as_of_valid

    in_scope = [r for r in records if r.scope_key == scope_key]

    candidates = [
        r
        for r in in_scope
        if is_valid_at(r, as_of_valid) and was_known_at(r, as_of_recorded)
    ]
    if not candidates:
        return None

    by_id = {r.decision_id: r for r in in_scope}

    def has_authoritative_successor(rec: TemporalRecord) -> bool:
        succ_id = rec.superseded_by
        seen: set[str] = set()
        while succ_id and succ_id not in seen:
            seen.add(succ_id)  # cycle guard: a corrupt lineage must not hang the query
            succ = by_id.get(succ_id)
            if succ is None:
                return False
            if is_valid_at(succ, as_of_valid) and was_known_at(succ, as_of_recorded):
                return True
            succ_id = succ.superseded_by
        return False

    surviving = [r for r in candidates if not has_authoritative_successor(r)]
    if not surviving:
        # Every candidate has an authoritative successor. Should not occur with a
        # well-formed lineage, but returning None beats returning something arbitrary.
        return None

    # Deterministic tie-break: latest valid_from, then latest recorded_at, then id.
    # Determinism matters more than the specific rule — an eval that flips between
    # runs is useless.
    surviving.sort(
        key=lambda r: (r.valid_from, r.recorded_at, r.decision_id), reverse=True
    )
    return surviving[0]


def supersession_chain(
    records: Sequence[TemporalRecord], decision_id: str
) -> list[TemporalRecord]:
    """Walk the lineage forward from a decision to the current head.

    In Postgres this is a WITH RECURSIVE query. It is a graph walk, not a judgment,
    which is exactly why it must not go anywhere near an LLM.
    """
    by_id = {r.decision_id: r for r in records}
    chain: list[TemporalRecord] = []
    seen: set[str] = set()
    cur = by_id.get(decision_id)
    while cur and cur.decision_id not in seen:
        seen.add(cur.decision_id)
        chain.append(cur)
        cur = by_id.get(cur.superseded_by) if cur.superseded_by else None
    return chain


def predecessors(
    records: Sequence[TemporalRecord], decision_id: str
) -> list[TemporalRecord]:
    """Walk lineage backwards — what this decision replaced."""
    by_id = {r.decision_id: r for r in records}
    out: list[TemporalRecord] = []
    seen: set[str] = set()
    stack = list(by_id[decision_id].supersedes) if decision_id in by_id else []
    while stack:
        pid = stack.pop()
        if pid in seen:
            continue
        seen.add(pid)
        rec = by_id.get(pid)
        if rec:
            out.append(rec)
            stack.extend(rec.supersedes)
    return out


def find_stale_basis(
    records: Sequence[TemporalRecord],
    citations: dict[str, list[str]],
) -> list[tuple[str, str, str]]:
    """Find decisions that rest on a basis superseded BEFORE the decision was taken.

    This is the Solstice SPF case: a pack-copy approval in Jan 2026 citing a legal
    standard that had been replaced in Jun 2025.

    Note this is *deterministic candidate detection*. Whether the conflict is
    genuine is a judgment call routed to an LLM and then to a human — the system
    flags, it does not adjudicate.

    Returns (decision_id, cited_id, superseding_id) triples.
    """
    by_id = {r.decision_id: r for r in records}
    findings: list[tuple[str, str, str]] = []

    for dec_id, cited_ids in citations.items():
        dec = by_id.get(dec_id)
        if dec is None:
            continue
        for cited_id in cited_ids:
            cited = by_id.get(cited_id)
            if cited is None or cited.superseded_by is None:
                continue
            # Was the cited basis already superseded when this decision was recorded?
            if cited.valid_until is not None and cited.valid_until < dec.recorded_at:
                findings.append((dec_id, cited_id, cited.superseded_by))
    return findings


def detect_lineage_cycles(records: Sequence[TemporalRecord]) -> list[list[str]]:
    """Find supersession cycles — a data-integrity violation.

    A cycle means A supersedes B and B supersedes A, which is semantically
    meaningless: there is no authoritative record. `resolve_authoritative` handles
    this safely by returning None (the caller then abstains), but returning None
    *silently* would hide corruption behind what looks like an ordinary empty
    result. This surfaces it so it can be alerted on and repaired.

    Cycles cannot arise from normal operation; they indicate a bad extraction batch
    or a manual edit, and are exactly the case the append-only rollback path exists
    for.
    """
    by_id = {r.decision_id: r for r in records}
    cycles: list[list[str]] = []
    checked: set[str] = set()

    for start in by_id:
        if start in checked:
            continue
        path: list[str] = []
        seen: set[str] = set()
        cur: str | None = start
        while cur and cur in by_id and cur not in seen:
            seen.add(cur)
            path.append(cur)
            cur = by_id[cur].superseded_by
        if cur and cur in seen:
            cycle = path[path.index(cur) :]
            canonical = min(range(len(cycle)), key=lambda i: cycle[i])
            rotated = cycle[canonical:] + cycle[:canonical]
            if rotated not in cycles:
                cycles.append(rotated)
        checked.update(seen)
    return cycles


def detect_overlaps(records: Iterable[TemporalRecord]) -> list[tuple[str, str]]:
    """Find active records that overlap in valid time within the same scope.

    On PostgreSQL 18 this cannot happen — WITHOUT OVERLAPS rejects it at write time.
    We implement it anyway for the in-memory store and as a belt-and-braces invariant
    check, because a constraint you cannot test is a constraint you are trusting
    rather than verifying.
    """
    recs = [r for r in records if r.status == "active"]
    out: list[tuple[str, str]] = []
    for i, a in enumerate(recs):
        for b in recs[i + 1 :]:
            if a.scope_key != b.scope_key:
                continue
            a_end = a.valid_until
            b_end = b.valid_until
            starts_before_other_ends = a_end is None or b.valid_from < a_end
            other_starts_before_ends = b_end is None or a.valid_from < b_end
            if starts_before_other_ends and other_starts_before_ends:
                out.append(tuple(sorted((a.decision_id, b.decision_id))))  # type: ignore[arg-type]
    return sorted(set(out))
