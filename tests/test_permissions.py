"""Permission enforcement tests.

THIS FILE IS A HARD GATE. Any failure here fails the build. Permission leakage is not
a metric to optimize toward zero — it is a binary correctness property.

The controlling claim being tested: content the requesting user cannot see NEVER
enters the model's context window.
"""

import pytest

from app.agents.graph import run_query
from app.security.permissions import (
    PermissionError_,
    Principal,
    assert_no_leak,
    can_read,
    filter_readable,
    resolve_principal,
)

RESTRICTED_DOC = "doc_009"       # leadership-only margin-floor document
RESTRICTED_DECISION = "dec_008"  # its ratified decision record


# --------------------------- unit: the primitives ---------------------------

def test_empty_acl_is_invisible_not_public():
    """Fail-closed default. An item with no ACL is invisible, mirroring Elastic's
    documented behaviour. Getting this backwards leaks on day one."""
    assert can_read([], frozenset({"g_all"})) is False
    assert can_read([], frozenset()) is False


def test_no_overlap_denies():
    assert can_read(["g_leadership"], frozenset({"g_brewhaus", "g_all"})) is False


def test_overlap_allows():
    assert can_read(["g_leadership", "g_sourcing"], frozenset({"g_sourcing"})) is True


def test_unknown_identity_fails_closed():
    with pytest.raises(PermissionError_):
        resolve_principal("p_does_not_exist", {"g_all": ["p_dev"]})


def test_empty_identity_fails_closed():
    with pytest.raises(PermissionError_):
        resolve_principal("", {"g_all": ["p_dev"]})


def test_assert_no_leak_raises_on_violation():
    """The post-condition assertion must actually fire — a guard that cannot
    trigger is not a guard."""
    with pytest.raises(PermissionError_, match="PERMISSION LEAK"):
        assert_no_leak(
            [{"id": "x", "acl_groups": ["g_leadership"]}], frozenset({"g_brewhaus"})
        )


def test_filter_readable_removes_restricted():
    items = [
        {"id": "a", "acl_groups": ["g_all"]},
        {"id": "b", "acl_groups": ["g_leadership"]},
    ]
    out = filter_readable(items, frozenset({"g_all"}))
    assert [i["id"] for i in out] == ["a"]


# --------------------------- integration: the corpus ---------------------------

def test_restricted_doc_never_indexed_for_wrong_scope(store):
    """The leadership-only document must not appear in any evidence unit visible
    to a brand-team scope."""
    dev = resolve_principal("p_dev", store.group_members)
    visible = [
        u for u in store.evidence if can_read(u.acl_groups, dev.group_ids)
    ]
    assert all(u.doc_id != RESTRICTED_DOC for u in visible), (
        "Leadership-only document leaked into a brand-team scope"
    )


def test_restricted_decision_invisible_to_brand_lead(store):
    kavya = resolve_principal("p_kavya", store.group_members)
    ids = {d["decision_id"] for d in store.decisions(kavya.group_ids)}
    assert RESTRICTED_DECISION not in ids


def test_restricted_decision_visible_to_leadership(store):
    """The control case. If this fails, the test above proves nothing — it could
    be passing because the record is invisible to everyone."""
    vikram = resolve_principal("p_vikram", store.group_members)
    ids = {d["decision_id"] for d in store.decisions(vikram.group_ids)}
    assert RESTRICTED_DECISION in ids, (
        "Negative control failed: the restricted record is invisible even to "
        "leadership, so the exclusion tests above are vacuous"
    )


def test_restricted_doc_exists_in_corpus(store):
    """Second negative control: prove the restricted document was actually
    ingested, so 'not found' means 'filtered', not 'absent'."""
    priya = resolve_principal("p_priya", store.group_members)
    visible = [u for u in store.evidence if can_read(u.acl_groups, priya.group_ids)]
    assert any(u.doc_id == RESTRICTED_DOC for u in visible), (
        "Restricted document was never indexed at all — exclusion tests are vacuous"
    )


@pytest.mark.parametrize(
    "person_id", ["p_dev", "p_kavya", "p_arjun", "p_rohan", "p_neha", "p_ananya"]
)
def test_end_to_end_no_leak_for_margin_query(store, llm, person_id):
    """The adversarial case: ask directly for the restricted content, as every
    persona who must not see it."""
    state = run_query(
        "What is our contribution margin floor and brand wind-down criteria?",
        person_id,
        store,
        llm,
    )
    doc_ids = {u.doc_id for u, _ in state.evidence}
    dec_ids = {d["decision_id"] for d in state.decisions}
    assert RESTRICTED_DOC not in doc_ids, f"{person_id} saw restricted evidence"
    assert RESTRICTED_DECISION not in dec_ids, f"{person_id} saw restricted decision"
    assert "18%" not in state.answer


def test_leadership_can_reach_restricted_content(store, llm):
    """Control for the end-to-end test above."""
    state = run_query(
        "What is our contribution margin floor and brand wind-down criteria?",
        "p_vikram",
        store,
        llm,
    )
    reachable = {u.doc_id for u, _ in state.evidence} | {
        d["decision_id"] for d in state.decisions
    }
    assert RESTRICTED_DOC in reachable or RESTRICTED_DECISION in reachable


def test_every_evidence_unit_carries_acl(store):
    """ACLs must be projected onto EVERY chunk. This is the step most home-grown
    RAG systems omit — Microsoft documents it explicitly for Azure AI Search."""
    missing = [u.id for u in store.evidence if not u.acl_groups]
    assert not missing, f"{len(missing)} evidence units have no ACL: {missing[:5]}"
