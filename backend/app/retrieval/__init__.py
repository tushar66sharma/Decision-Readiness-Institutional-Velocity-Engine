"""Retrieval package — hybrid search with permission/temporal pre-filtering.

Public surface:
- `LexicalRetriever` — BM25-style token matching
- `DenseRetriever` — cosine similarity over embeddings
- `StructuredRetriever` — direct decision lookup
- `RetrievalPlan` / `get_plan` — rules-based retriever mix per intent
"""

from .lexical import LexicalRetriever
from .dense import DenseRetriever
from .structured import StructuredRetriever
from .planner import RetrievalPlan, get_plan
from .embeddings import EmbeddingProvider, get_embedder
from .fusion import BM25, cosine, rrf_fuse, tokenize

__all__ = [
    "LexicalRetriever",
    "DenseRetriever",
    "StructuredRetriever",
    "RetrievalPlan",
    "get_plan",
    "EmbeddingProvider",
    "get_embedder",
    "BM25",
    "cosine",
    "rrf_fuse",
    "tokenize",
]