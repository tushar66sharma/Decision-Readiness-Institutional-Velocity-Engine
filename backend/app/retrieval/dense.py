"""Dense retriever — in-memory cosine similarity over hashing embeddings.

This is the pure-Python analogue of pgvector HNSW ANN search.
It is deliberately simple: the prototype proves the *architecture* (pre-filter
by permission + time, then fuse), not the production-grade ANN index.

The hashing embedder is deterministic and has no external dependencies.
Use `EMBEDDING_MODE=local` for semantic embeddings (sentence-transformers).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .embeddings import EmbeddingProvider, get_embedder
from .fusion import cosine


@dataclass
class DenseResult:
    doc_id: str
    score: float


class DenseRetriever:
    """In-memory dense search using cosine similarity over embeddings."""

    def __init__(self, evidence_by_id: dict[str, Any], embedder: EmbeddingProvider | None = None):
        self._evidence = evidence_by_id
        self._embedder = embedder or get_embedder("hashing")

    def search(
        self,
        query: str,
        allowed_ids: set[str],
        limit: int = 20,
    ) -> list[DenseResult]:
        """Return top-k dense matches restricted to the allowed set.

        The `allowed_ids` set is the permission + temporal + brand/domain
        pre-filter applied BEFORE retrieval — never after.
        """
        if not allowed_ids:
            return []

        qvec = self._embedder.embed(query)
        scored = [
            (doc_id, cosine(qvec, self._evidence[doc_id].embedding))
            for doc_id in allowed_ids
        ]
        scored.sort(key=lambda kv: (-kv[1], kv[0]))

        return [
            DenseResult(doc_id=doc_id, score=score)
            for doc_id, score in scored[:limit]
            if score > 0
        ]