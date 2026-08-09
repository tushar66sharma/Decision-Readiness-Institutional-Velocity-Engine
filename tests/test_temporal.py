"""Bitemporal reasoning tests — the differentiator.

These are the tests that prove the system answers "what was true THEN" differently
from "what is authoritative NOW". No document-search product passes this file.
"""

from datetime import datetime, timezone

import pytest

from app.temporal import (
    TemporalRecord,
    detect_lineage_cycles,
    detect_overlaps,
    find_stale_basis,
    is_valid_at,
    predecessors,
    resolve_authoritative,
    supersession_chain,
    was_known_at,
)
from conftest import utc

SOURCING = "vanya:sourcing"


@pytest.fixture
def supplier_chain() -> list[TemporalRecord]:
    """The seeded Vanya supplier reversal.

    dec_001 Meridian : valid 2024-11-15 -> 2025-09-30, superseded by dec_002
    dec_002 Kaveri   : valid 2025-10-01 -> open, active
    """
    return [
        TemporalRecord(
            decision_id="dec_001",
            scope_key=SOURCING,
            valid_from=utc(2024, 11, 15),
            valid_until=utc(2025, 10, 1),
            recorded_at=utc(2024, 11, 8),
            superseded_by="dec_002",
            status="superseded",
        ),
        TemporalRecord(
            decision_id="dec_002",
            scope_key=SOURCING,
            valid_from=utc(2025, 10, 1),
            valid_until=None,
            recorded_at=utc(2025, 9, 12),
            supersedes=("dec_001",),
            status="active",
        ),
    ]


# --------------------------- interval semantics ---------------------------

def test_half_open_interval_excludes_end(supplier_chain):
    """[start, end) — adjacent ranges must tile without overlap. The boundary
    instant belongs to the successor, not the predecessor."""
    meridian = supplier_chain[0]
    assert is_valid_at(meridian, utc(2025, 9, 30)) is True
    assert is_valid_at(meridian, utc(2025, 10, 1)) is False


def test_open_ended_range_has_no_upper_bound(supplier_chain):
    kaveri = supplier_chain[1]
    assert is_valid_at(kaveri, utc(2030, 1, 1)) is True


def test_before_start_is_not_valid(supplier_chain):
    assert is_valid_at(supplier_chain[0], utc(2024, 11, 14)) is False


# --------------------------- the three questions ---------------------------

def test_who_is_our_supplier_now(supplier_chain):
    auth = resolve_authoritative(supplier_chain, SOURCING, utc(2026, 8, 10))
    assert auth is not None and auth.decision_id == "dec_002"


def test_who_was_our_supplier_in_march_2025(supplier_chain):
    """THE test. A naive system returns today's answer for a historical question."""
    auth = resolve_authoritative(supplier_chain, SOURCING, utc(2025, 3, 1))
    assert auth is not None and auth.decision_id == "dec_001", (
        "Historical query returned the current record — temporal reasoning is broken"
    )


def test_what_did_we_believe_in_march_2025(supplier_chain):
    """Both axes. In March 2025 we believed Meridian was fine — the lead-time
    failure had not yet been recorded (dec_002 was recorded 2025-09-12)."""
    auth = resolve_authoritative(
        supplier_chain, SOURCING,
        as_of_valid=utc(2025, 3, 1),
        as_of_recorded=utc(2025, 3, 1),
    )
    assert auth is not None and auth.decision_id == "dec_001"
    assert was_known_at(supplier_chain[1], utc(2025, 3, 1)) is False, (
        "The replacement decision was not yet known in March 2025"
    )


def test_transaction_time_is_independent_of_valid_time(supplier_chain):
    """Asking about March 2025 with today's knowledge still returns Meridian as
    what governed then — but we now additionally know it was superseded."""
    auth = resolve_authoritative(
        supplier_chain, SOURCING,
        as_of_valid=utc(2025, 3, 1),
        as_of_recorded=utc(2026, 8, 10),
    )
    assert auth is not None and auth.decision_id == "dec_001"
    assert auth.superseded_by == "dec_002"


# --------------------------- lineage ---------------------------

def test_supersession_chain_walks_forward(supplier_chain):
    chain = supersession_chain(supplier_chain, "dec_001")
    assert [c.decision_id for c in chain] == ["dec_001", "dec_002"]


def test_predecessors_walk_backward(supplier_chain):
    prior = predecessors(supplier_chain, "dec_002")
    assert [p.decision_id for p in prior] == ["dec_001"]


def test_cycle_in_lineage_terminates_and_refuses_to_guess():
    """A corrupt lineage must terminate, and must NOT invent an answer.

    With a mutual supersession cycle there is no authoritative record, so returning
    None (which makes the caller abstain) is the correct, safe outcome — picking one
    arbitrarily would be worse than saying nothing.
    """
    a = TemporalRecord("a", "s", utc(2024, 1, 1), None, utc(2024, 1, 1), superseded_by="b")
    b = TemporalRecord("b", "s", utc(2024, 1, 1), None, utc(2024, 1, 1), superseded_by="a")

    assert len(supersession_chain([a, b], "a")) == 2  # terminates
    assert resolve_authoritative([a, b], "s", utc(2025, 1, 1)) is None


def test_lineage_cycle_is_surfaced_not_silent():
    """Returning None safely is necessary but not sufficient — corruption must be
    detectable rather than hidden behind an ordinary-looking empty result."""
    a = TemporalRecord("a", "s", utc(2024, 1, 1), None, utc(2024, 1, 1), superseded_by="b")
    b = TemporalRecord("b", "s", utc(2024, 1, 1), None, utc(2024, 1, 1), superseded_by="a")
    cycles = detect_lineage_cycles([a, b])
    assert cycles and set(cycles[0]) == {"a", "b"}


def test_seeded_corpus_has_no_lineage_cycles(store):
    assert detect_lineage_cycles(store.temporal_records()) == []


def test_no_authoritative_record_outside_all_ranges(supplier_chain):
    assert resolve_authoritative(supplier_chain, SOURCING, utc(2020, 1, 1)) is None


def test_unknown_scope_returns_none(supplier_chain):
    assert resolve_authoritative(supplier_chain, "nonexistent:domain", utc(2026, 1, 1)) is None


# --------------------------- invariants ---------------------------

def test_overlap_detection_finds_conflicts():
    """On PG18 WITHOUT OVERLAPS makes this impossible at write time. We verify the
    invariant rather than trusting it."""
    a = TemporalRecord("a", "s", utc(2024, 1, 1), utc(2025, 1, 1), utc(2024, 1, 1))
    b = TemporalRecord("b", "s", utc(2024, 6, 1), utc(2025, 6, 1), utc(2024, 6, 1))
    assert detect_overlaps([a, b]) == [("a", "b")]


def test_adjacent_ranges_do_not_overlap(supplier_chain):
    """The seeded chain must be clean: dec_001 ends exactly where dec_002 begins."""
    active = [
        TemporalRecord(r.decision_id, r.scope_key, r.valid_from, r.valid_until,
                       r.recorded_at, r.recorded_until, r.supersedes,
                       r.superseded_by, "active")
        for r in supplier_chain
    ]
    assert detect_overlaps(active) == []


def test_seeded_corpus_has_no_overlapping_active_decisions(store):
    """Run the invariant over the real seeded data."""
    assert detect_overlaps(store.temporal_records()) == []


# --------------------------- stale basis (the SPF case) ---------------------------

def test_detects_decision_resting_on_superseded_policy(store):
    """dec_005 (Solstice SPF, Jan 2026) cites dec_003 (claims standard v1), which
    was superseded by dec_004 in June 2025 — seven months earlier."""
    findings = find_stale_basis(store.temporal_records(), store.citations())
    pairs = {(f[0], f[1]) for f in findings}
    assert ("dec_005", "dec_003") in pairs, (
        "Failed to detect that the SPF claim rests on a superseded legal standard"
    )


def test_stale_basis_names_the_superseding_record(store):
    findings = find_stale_basis(store.temporal_records(), store.citations())
    match = [f for f in findings if f[0] == "dec_005"]
    assert match and match[0][2] == "dec_004"


def test_valid_citation_is_not_flagged(store):
    """dec_007 (Solstice sourcing, Feb 2026) cites dec_002, which was still
    authoritative. It must NOT be flagged — a detector that fires on everything
    is worthless."""
    findings = find_stale_basis(store.temporal_records(), store.citations())
    assert all(f[0] != "dec_007" for f in findings)
