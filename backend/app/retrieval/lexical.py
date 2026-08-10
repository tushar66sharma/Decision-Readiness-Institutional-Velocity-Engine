"""Lexical retriever — in-memory BM25-style search over tokenized evidence.

This is the pure-Python analogue of PostgreSQL's tsvector GIN index.
It is deliberately simple: the prototype proves the *architecture* (pre-filter
by permission + time, then fuse), not the production-grade ranking function.

PostgreSQL's `ts_rank_cd` (cover density) is not BM25 — no IDF, no TF
saturation, no doc-length normalization. We call it what it is and expose
`rrf_k` and per-retriever weights as tuned config, not hardcoded constants
(§3.2 in 03-system-architecture.md).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from .fusion import BM25


@dataclass
class LexicalResult:
    doc_id: str
    score: float


class LexicalRetriever:
    """In-memory lexical search using the same BM25 implementation as fusion.

    The index is built once at InMemoryStore init (see `_load_corpus`).
    """

    def __init__(self, bm25: BM25, evidence_by_id: dict[str, Any]):
        self._bm25 = bm25
        self._evidence = evidence_by_id

    def search(
        self,
        query: str,
        allowed_ids: set[str],
        limit: int = 20,
    ) -> list[LexicalResult]:
        """Return top-k lexical matches restricted to the allowed set.

        The `allowed_ids` set is the permission + temporal + brand/domain
        pre-filter applied BEFORE retrieval — never after.
        """
        if not allowed_ids:
            return []

        ranked = [
            doc_id
            for doc_id, _ in self._bm25.search(query, limit=limit * 3)
            if doc_id in allowed_ids
        ][:limit]

        # BM25 scores are not returned directly; we use the rank position
        # as the signal for RRF fusion. The actual scores are fused later.
        return [LexicalResult(doc_id=doc_id, score=1.0 / (i + 1)) for i, doc_id in enumerate(ranked)]