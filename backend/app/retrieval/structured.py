"""Structured retriever — direct DecisionRecord lookup by entity/ID.

This is the third retrieval channel. While lexical and dense search over
evidence chunks, the structured retriever looks up ratified decisions
directly. It is essential for queries like "Why did we make decision X?"
where the entity (decision_id, brand, domain) is known.

This is not a fallback — it is a first-class retriever with its own
weight in RRF fusion. The planner decides the mix per intent.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .fusion import tokenize


@dataclass
class StructuredResult:
    decision_id: str
    score: float


class StructuredRetriever:
    """Direct decision lookup by entity matching."""

    def __init__(self, decisions: list[dict]):
        self._decisions = decisions
        # Build an index: brand:domain -> decision_ids, plus title terms
        self._by_scope: dict[str, list[str]] = {}
        self._title_terms: dict[str, set[str]] = {}
        for d in decisions:
            scope = f"{d.get('brand_id') or 'portfolio'}:{d['domain']}"
            self._by_scope.setdefault(scope, []).append(d["decision_id"])
            title = d.get("title", "")
            self._title_terms[d["decision_id"]] = set(tokenize(title))

    def search(
        self,
        query: str,
        scope: frozenset[str],
        limit: int = 10,
    ) -> list[StructuredResult]:
        """Find decisions matching the query terms in their title/scope.

        The `scope` is the permission-prefiltered set of readable decisions.
        """
        if not scope:
            return []

        query_terms = set(tokenize(query))
        if not query_terms:
            return []

        candidates = []
        for d in self._decisions:
            if not any(g in scope for g in d.get("acl_groups") or []):
                continue
            title_terms = self._title_terms.get(d["decision_id"], set())
            overlap = len(query_terms & title_terms)
            if overlap:
                candidates.append((d["decision_id"], overlap))

        candidates.sort(key=lambda x: (-x[1], x[0]))
        return [StructuredResult(decision_id=did, score=score) for did, score in candidates[:limit]]