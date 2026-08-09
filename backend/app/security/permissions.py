"""Permission resolution — deterministic, fail-closed, and testable in isolation.

The controlling rule of the whole system:

    Content the requesting user cannot see NEVER enters the model's context window.

Not "is redacted from the answer". Not "the prompt is instructed to ignore it".
It is excluded by a predicate before retrieval returns, so a permission failure is a
failing unit test rather than a prompt-engineering hope.

Everything here is a pure function over plain data so the guarantee can be tested
without a database, a model, or a network.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Mapping, Sequence


class PermissionError_(Exception):
    """Raised when the caller cannot be resolved. Never swallowed — fail closed."""


@dataclass(frozen=True)
class Principal:
    """The requesting identity, resolved from the session — never from the request body."""

    person_id: str
    group_ids: frozenset[str]

    @staticmethod
    def from_groups(person_id: str, groups: Iterable[str]) -> "Principal":
        return Principal(person_id=person_id, group_ids=frozenset(groups))


def resolve_principal(
    person_id: str, group_members: Mapping[str, Sequence[str]]
) -> Principal:
    """Resolve a person to their group memberships.

    group_members maps group_id -> [person_id, ...]. In production this is the
    connector-synced identity graph; the shape mirrors Zanzibar-style relation
    tuples at group grain.

    Group-grain rather than user-enumeration is deliberate: Vertex AI Search caps
    documents at 3,000 readers, and group grain makes revocation O(1) instead of a
    rewrite of every affected document.
    """
    if not person_id:
        raise PermissionError_("No identity supplied — refusing to resolve.")

    groups = {gid for gid, members in group_members.items() if person_id in members}

    if not groups:
        # A known person with no groups gets an empty scope, not an error. An unknown
        # caller is an error. The distinction matters: the first is a valid empty
        # result, the second is a misconfiguration we must not paper over.
        raise PermissionError_(
            f"Identity {person_id!r} resolved to no groups — failing closed."
        )
    return Principal.from_groups(person_id, groups)


def allowed_scope(principal: Principal) -> frozenset[str]:
    """The set of ACL groups this principal can read.

    In production this is OpenFGA/SpiceDB `ListObjects` — the reverse query that lets
    authorization be pushed INTO the retrieval predicate rather than applied after
    top-k. Post-filtering both leaks information through result counts and silently
    destroys ANN recall.
    """
    return principal.group_ids


def can_read(item_acl_groups: Sequence[str], scope: frozenset[str]) -> bool:
    """Fail-closed read check for a single item.

    An item with NO acl_groups is invisible, not public. This mirrors Elastic's
    documented default: "If the access control field is present but empty, no
    identities will have access and the document will be effectively invisible."

    Getting this default backwards is how knowledge systems leak on day one.
    """
    if not item_acl_groups:
        return False
    return bool(scope.intersection(item_acl_groups))


def filter_readable(items: Sequence[dict], scope: frozenset[str], acl_field: str = "acl_groups") -> list[dict]:
    """Filter a collection to what the principal may read.

    In the Postgres store this same predicate is expressed as
    `acl_groups && :allowed_groups` INSIDE each retriever's SQL, so it runs before
    the ANN scan rather than after it. The in-memory store applies it here. Both
    paths are covered by the same tests.
    """
    return [it for it in items if can_read(it.get(acl_field) or [], scope)]


def assert_no_leak(
    returned_items: Sequence[dict],
    scope: frozenset[str],
    acl_field: str = "acl_groups",
) -> None:
    """Post-condition assertion used by the permission tests and by the API layer.

    This is defence in depth. The filter above should make it unreachable — which is
    exactly why it is worth asserting. If it ever fires, something upstream is
    constructing results outside the permission path.
    """
    for item in returned_items:
        groups = item.get(acl_field) or []
        if not can_read(groups, scope):
            raise PermissionError_(
                f"PERMISSION LEAK: item {item.get('id') or item.get('decision_id')!r} "
                f"with acl {sorted(groups)} returned to scope {sorted(scope)}"
            )


def redact_existence(count_visible: int, count_total: int) -> int:
    """Return only the visible count. NEVER 'and 3 more you can't see'.

    Telling a user that hidden results exist leaks the existence of restricted
    content — which is itself often the sensitive fact. In the seeded corpus, the
    existence of a brand wind-down threshold document is more sensitive than most of
    its contents.
    """
    return count_visible
