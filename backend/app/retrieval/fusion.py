"""Reciprocal Rank Fusion and lexical scoring — deterministic retrieval mechanics.

RRF (Cormack, Clarke & Buettcher, SIGIR 2009):

    score(d) = SUM_over_retrievers  weight_i / (k + rank_i(d))

Its real engineering virtue is SCORE-SCALE INDEPENDENCE. Lexical relevance scores and
cosine similarities are not commensurable, so summing them directly is meaningless.
RRF fuses *ranks*, sidestepping normalization entirely — and it is unsupervised, which
matters when there are zero labelled relevance judgements on day one.

On k: the paper says k=60 "was fixed during a pilot investigation and not altered
during subsequent validation", and its own sensitivity table shows MAP nearly flat from
k=10 to k=100 with the maximum at k=80. So k is CONFIGURATION here, not a constant.
Treating 60 as a magic number is a cargo cult.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Sequence

DEFAULT_RRF_K = 60


@dataclass(frozen=True)
class Scored:
    doc_id: str
    score: float
    retriever: str


def rrf_fuse(
    ranked_lists: dict[str, Sequence[str]],
    weights: dict[str, float] | None = None,
    k: int = DEFAULT_RRF_K,
) -> list[tuple[str, float]]:
    """Fuse ranked ID lists into one ranking.

    ranked_lists maps retriever name -> ordered doc ids (best first).
    Returns (doc_id, score) sorted best first.
    """
    if k <= 0:
        raise ValueError("rrf_k must be positive")

    weights = weights or {}
    scores: dict[str, float] = {}

    for retriever, ids in ranked_lists.items():
        w = weights.get(retriever, 1.0)
        for rank0, doc_id in enumerate(ids):
            rank = rank0 + 1  # RRF is 1-indexed
            scores[doc_id] = scores.get(doc_id, 0.0) + w / (k + rank)

    # Sort by score desc, then doc_id asc so ties are deterministic across runs.
    # A retrieval eval that reorders between identical runs is worthless.
    return sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))


# ---------------------------------------------------------------------------
# Lexical scoring
#
# The Postgres store uses tsvector + GIN + websearch_to_tsquery + ts_rank_cd.
# We deliberately DO NOT call that "BM25-style": PostgreSQL's ranking has no IDF,
# no term-frequency saturation and no document-length normalization, and its own
# docs concede "it is impossible to produce a fair normalization".
#
# The in-memory store implements real BM25 below so the two paths are comparable
# and so the lexical channel is testable without a database.
# ---------------------------------------------------------------------------

_TOKEN = re.compile(r"[a-z0-9]+")

# Stopwords. Kept deliberately narrow on the noun side — over-aggressive stopping
# removes exactly the operational tokens (SKU codes, short brand names) that the
# lexical channel exists to catch.
#
# Interrogatives and auxiliaries ARE stopped. Leaving them in was a real bug: a
# question like "What is our policy on X?" matched documents on the token "what",
# which made the abstention gate unreachable because every query always "matched"
# something.
_STOP = frozenset(
    """a an and are as at be by for from has have in is it its of on or that the to was were with
    we our us you your this these those
    what why how when where which who whom whose
    did do does done doing can could should would will shall may might must
    there here about into over under than then them they their
    if but not no nor so such only just also very more most any some
    i me my he she his her him been being am""".split()
)


def tokenize(text: str) -> list[str]:
    return [t for t in _TOKEN.findall(text.lower()) if t not in _STOP and len(t) > 1]


class BM25:
    """Okapi BM25 (Robertson & Zaragoza).

    Present for two reasons: it makes the lexical channel real and testable without
    Postgres, and it is what `pg_textsearch` would give us as the documented Phase-2
    upgrade — so the in-memory path is a preview of that, not a toy.
    """

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self._docs: dict[str, list[str]] = {}
        self._tf: dict[str, Counter[str]] = {}
        self._df: Counter[str] = Counter()
        self._avgdl: float = 0.0

    def add(self, doc_id: str, text: str) -> None:
        toks = tokenize(text)
        self._docs[doc_id] = toks
        tf = Counter(toks)
        self._tf[doc_id] = tf
        for term in tf:
            self._df[term] += 1
        total = sum(len(t) for t in self._docs.values())
        self._avgdl = total / len(self._docs) if self._docs else 0.0

    def search(self, query: str, limit: int = 100) -> list[tuple[str, float]]:
        q_terms = tokenize(query)
        if not q_terms or not self._docs:
            return []

        n = len(self._docs)
        results: list[tuple[str, float]] = []

        for doc_id, toks in self._docs.items():
            dl = len(toks)
            tf = self._tf[doc_id]
            score = 0.0
            for term in q_terms:
                f = tf.get(term, 0)
                if f == 0:
                    continue
                df = self._df[term]
                # BM25 IDF with the +0.5 smoothing that keeps it non-negative.
                idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
                denom = f + self.k1 * (1 - self.b + self.b * (dl / self._avgdl if self._avgdl else 1))
                score += idf * (f * (self.k1 + 1)) / denom
            if score > 0:
                results.append((doc_id, score))

        results.sort(key=lambda kv: (-kv[1], kv[0]))
        return results[:limit]


def cosine(a: Sequence[float], b: Sequence[float]) -> float:
    """Cosine similarity. In Postgres this is pgvector's `<=>` operator."""
    if len(a) != len(b):
        raise ValueError("dimension mismatch")
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)
