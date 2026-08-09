"""Embedding providers behind one interface.

Three implementations, selected by config:

  hashing  — deterministic, zero-dependency, offline. The DEFAULT.
  local    — sentence-transformers bge-small-en-v1.5 (384-dim, MIT)
  voyage   — hosted. Anthropic does not offer an embedding model and recommends
             Voyage AI; voyage-4-nano is Apache-2.0 open-weight.

Why hashing is the default: the demo and the test suite must run with no API key, no
model download, and no network, and must produce byte-identical results on every run.
An evaluation harness whose numbers drift because a model was re-downloaded is not an
evaluation harness.

EMBEDDING_DIM is configuration, never a hardcoded constant — the whole point is that
swapping to voyage-4 (1024-dim) is a migration parameter, not a rewrite.
"""

from __future__ import annotations

import hashlib
import math
from typing import Protocol, Sequence

from ..retrieval.fusion import tokenize


class EmbeddingProvider(Protocol):
    dim: int

    def embed(self, text: str) -> list[float]: ...


class HashingEmbedder:
    """Deterministic hashed bag-of-words projection with sub-word character n-grams.

    This is NOT a semantic model and we do not pretend otherwise. It gives the dense
    channel real, reproducible behaviour that differs from the lexical channel —
    enough to exercise fusion, filtering and the ANN code path honestly — without a
    model download.

    The character n-grams matter: they give partial credit for morphological variants
    ("supplier"/"suppliers", "supersede"/"superseded"), which is where a pure
    token-hash projection would behave nothing like a real embedder.
    """

    def __init__(self, dim: int = 384, ngram: int = 4) -> None:
        if dim <= 0:
            raise ValueError("dim must be positive")
        self.dim = dim
        self.ngram = ngram

    def _bucket(self, feature: str) -> tuple[int, float]:
        h = hashlib.blake2b(feature.encode("utf-8"), digest_size=8).digest()
        idx = int.from_bytes(h[:4], "big") % self.dim
        # Signed hashing reduces collision bias — colliding features cancel rather
        # than always reinforcing.
        sign = 1.0 if h[4] & 1 else -1.0
        return idx, sign

    def embed(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        tokens = tokenize(text)

        for tok in tokens:
            idx, sign = self._bucket(tok)
            vec[idx] += sign

            if len(tok) > self.ngram:
                for i in range(len(tok) - self.ngram + 1):
                    gidx, gsign = self._bucket(f"#{tok[i : i + self.ngram]}")
                    vec[gidx] += gsign * 0.35

        norm = math.sqrt(sum(v * v for v in vec))
        if norm == 0:
            return vec
        return [v / norm for v in vec]


class LocalEmbedder:
    """sentence-transformers bge-small-en-v1.5 — 384-dim, MIT licence.

    Note the query prefix. bge-v1.5 is trained with an asymmetric instruction on the
    QUERY side only. Applying it to documents as well is a classic and silent RAG bug:
    recall degrades and nothing errors.
    """

    QUERY_PREFIX = "Represent this sentence for searching relevant passages: "

    def __init__(self, model_name: str = "BAAI/bge-small-en-v1.5", dim: int = 384) -> None:
        from sentence_transformers import SentenceTransformer  # imported lazily

        self._model = SentenceTransformer(model_name)
        self.dim = dim

    def embed(self, text: str, is_query: bool = False) -> list[float]:
        payload = f"{self.QUERY_PREFIX}{text}" if is_query else text
        return self._model.encode(payload, normalize_embeddings=True).tolist()


def get_embedder(mode: str = "hashing", dim: int = 384) -> EmbeddingProvider:
    if mode == "local":
        return LocalEmbedder(dim=dim)
    if mode == "hashing":
        return HashingEmbedder(dim=dim)
    raise ValueError(
        f"Unknown embedding mode {mode!r}. Use 'hashing' (offline, default) or 'local'."
    )


def embed_many(provider: EmbeddingProvider, texts: Sequence[str]) -> list[list[float]]:
    return [provider.embed(t) for t in texts]
