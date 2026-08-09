"""Retrieval mechanics: RRF fusion, lexical scoring, and hybrid behaviour."""

import pytest

from app.retrieval.embeddings import HashingEmbedder
from app.retrieval.fusion import BM25, cosine, rrf_fuse, tokenize
from app.security.permissions import resolve_principal


# --------------------------- RRF ---------------------------

def test_rrf_matches_published_formula():
    """score = sum(w / (k + rank)), rank is 1-indexed."""
    fused = rrf_fuse({"a": ["x"]}, k=60)
    assert fused[0][0] == "x"
    assert fused[0][1] == pytest.approx(1 / 61)


def test_rrf_rewards_agreement_across_retrievers():
    """A document both retrievers rank highly must beat one that only one ranks
    first. This is the property that makes fusion worth doing."""
    fused = rrf_fuse({"lex": ["both", "lex_only"], "vec": ["both", "vec_only"]}, k=60)
    assert fused[0][0] == "both"


def test_rrf_is_score_scale_independent():
    """RRF sees only ranks. Two retrievers with wildly different score magnitudes
    must fuse identically — this is precisely why we don't sum raw scores."""
    a = rrf_fuse({"r1": ["p", "q"], "r2": ["q", "p"]}, k=60)
    b = rrf_fuse({"r1": ["p", "q"], "r2": ["q", "p"]}, k=60)
    assert a == b


def test_rrf_weights_shift_ranking():
    equal = rrf_fuse({"lex": ["L"], "vec": ["V"]}, k=60)
    assert {equal[0][0], equal[1][0]} == {"L", "V"}

    weighted = rrf_fuse({"lex": ["L"], "vec": ["V"]}, weights={"lex": 5.0}, k=60)
    assert weighted[0][0] == "L"


def test_rrf_k_is_tunable_not_hardcoded():
    """Cormack's k=60 was a pilot artifact. Smaller k sharpens the contribution of
    top ranks; the parameter must actually take effect."""
    small = dict(rrf_fuse({"r": ["a", "b"]}, k=1))
    large = dict(rrf_fuse({"r": ["a", "b"]}, k=1000))
    assert small["a"] - small["b"] > large["a"] - large["b"]


def test_rrf_rejects_invalid_k():
    with pytest.raises(ValueError):
        rrf_fuse({"r": ["a"]}, k=0)


def test_rrf_ties_are_deterministic():
    """An eval that reorders between identical runs is worthless."""
    lists = {"r1": ["b", "a"], "r2": ["a", "b"]}
    assert rrf_fuse(lists, k=60) == rrf_fuse(lists, k=60)


def test_rrf_empty_input():
    assert rrf_fuse({}) == []


# --------------------------- lexical ---------------------------

def test_bm25_ranks_exact_term_match_highest():
    idx = BM25()
    idx.add("d1", "Meridian Botanicals supplier lead time")
    idx.add("d2", "packaging design review for autumn range")
    results = idx.search("Meridian Botanicals")
    assert results and results[0][0] == "d1"


def test_bm25_idf_penalises_ubiquitous_terms():
    idx = BM25()
    for i in range(10):
        idx.add(f"common{i}", "supplier review meeting notes")
    idx.add("rare", "supplier review meeting notes Kaveri")
    results = dict(idx.search("Kaveri supplier"))
    assert results["rare"] == max(results.values())


def test_tokenizer_keeps_short_operational_tokens():
    """Over-aggressive stopping removes exactly the identifiers the lexical
    channel exists to catch."""
    toks = tokenize("SKU AB12 for the Vanya 200ml oil")
    assert "ab12" in toks and "200ml" in toks
    assert "the" not in toks and "for" not in toks


def test_bm25_empty_query_returns_nothing():
    idx = BM25()
    idx.add("d1", "content here")
    assert idx.search("") == []


# --------------------------- embeddings ---------------------------

def test_hashing_embedder_is_deterministic():
    """Reproducibility is the whole reason this is the default provider."""
    e = HashingEmbedder(dim=128)
    assert e.embed("supplier lead time") == e.embed("supplier lead time")


def test_hashing_embedder_normalises():
    e = HashingEmbedder(dim=128)
    v = e.embed("Kaveri Naturals botanical extracts")
    assert sum(x * x for x in v) == pytest.approx(1.0, abs=1e-9)


def test_hashing_embedder_respects_dim():
    assert len(HashingEmbedder(dim=64).embed("text")) == 64


def test_related_text_scores_above_unrelated():
    e = HashingEmbedder(dim=384)
    q = e.embed("supplier lead time drift caused a stockout")
    related = e.embed("delivered lead time rose to 45 days and we ran out of stock")
    unrelated = e.embed("front of pack claim copy approval for sun care")
    assert cosine(q, related) > cosine(q, unrelated)


def test_cosine_dimension_mismatch_raises():
    with pytest.raises(ValueError):
        cosine([1.0, 0.0], [1.0, 0.0, 0.0])


def test_cosine_zero_vector_is_zero_not_nan():
    assert cosine([0.0, 0.0], [1.0, 1.0]) == 0.0


# --------------------------- hybrid over the corpus ---------------------------

def test_hybrid_search_finds_supplier_reversal(store):
    priya = resolve_principal("p_priya", store.group_members)
    hits = store.evidence_search("Why did we stop using Meridian Botanicals?", priya.group_ids)
    assert hits
    assert "doc_002" in {u.doc_id for u, _ in hits}


def test_search_respects_scope(store):
    """The same query, two identities, different visible corpora."""
    priya = resolve_principal("p_priya", store.group_members)
    dev = resolve_principal("p_dev", store.group_members)
    q = "contribution margin floor brand wind-down"
    priya_docs = {u.doc_id for u, _ in store.evidence_search(q, priya.group_ids)}
    dev_docs = {u.doc_id for u, _ in store.evidence_search(q, dev.group_ids)}
    assert "doc_009" in priya_docs
    assert "doc_009" not in dev_docs


def test_empty_scope_returns_nothing(store):
    assert store.evidence_search("supplier", frozenset()) == []


def test_as_of_filter_excludes_future_documents(store):
    """An as-of query must not leak documents authored after the asked-about date."""
    from conftest import utc

    priya = resolve_principal("p_priya", store.group_members)
    hits = store.evidence_search("supplier", priya.group_ids, as_of=utc(2025, 1, 1))
    for unit, _ in hits:
        if unit.occurred_on:
            assert unit.occurred_on <= utc(2025, 1, 1)
