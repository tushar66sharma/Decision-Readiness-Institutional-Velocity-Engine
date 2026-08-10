"""Retrieval planner — rules-based mix of retrievers per intent.

This is NOT an LLM call. The intent → retriever mix mapping is a lookup table.
Using an LLM for this would add latency, cost, and nondeterminism for a
decision that is a fixed policy: "decision_reconstruction" queries need
structured + lexical; "cross_brand_precedent" needs lexical + dense, etc.

The planner is the one place where the retrieval strategy is configurable.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

from ..agents.graph import Intent


@dataclass
class RetrievalPlan:
    """The retrieval strategy for a query.

    All three retrievers run in parallel; their candidate sets are fused
    by RRF. Weights and candidate_k are tunable per intent.
    """
    use_lexical: bool = True
    use_dense: bool = True
    use_structured: bool = False
    lexical_weight: float = 1.0
    dense_weight: float = 1.0
    structured_weight: float = 1.0
    candidate_k: int = 60
    rrf_k: int = 60


# Intent → retrieval plan mapping. This is the entire retrieval strategy.
# The weights are starting points; `03-system-architecture.md §3.2` argues
# that k=60 is a pilot-study artifact and these should be tuned.
PLANS: dict[Intent, RetrievalPlan] = {
    "decision_reconstruction": RetrievalPlan(
        use_lexical=True,
        use_dense=True,
        use_structured=True,
        lexical_weight=1.0,
        dense_weight=0.7,
        structured_weight=1.5,
        candidate_k=80,
        rrf_k=80,
    ),
    "cross_brand_precedent": RetrievalPlan(
        use_lexical=True,
        use_dense=True,
        use_structured=False,
        lexical_weight=1.0,
        dense_weight=1.2,
        structured_weight=0.0,
        candidate_k=60,
        rrf_k=60,
    ),
    "outcome_lookup": RetrievalPlan(
        use_lexical=True,
        use_dense=True,
        use_structured=True,
        lexical_weight=1.2,
        dense_weight=0.8,
        structured_weight=1.0,
        candidate_k=60,
        rrf_k=80,
    ),
    "validity_check": RetrievalPlan(
        use_lexical=True,
        use_dense=True,
        use_structured=True,
        lexical_weight=1.0,
        dense_weight=0.8,
        structured_weight=1.2,
        candidate_k=80,
        rrf_k=80,
    ),
    "contradiction_check": RetrievalPlan(
        use_lexical=True,
        use_dense=True,
        use_structured=False,
        lexical_weight=1.0,
        dense_weight=1.0,
        structured_weight=0.0,
        candidate_k=60,
        rrf_k=60,
    ),
    "recommendation": RetrievalPlan(
        use_lexical=True,
        use_dense=True,
        use_structured=True,
        lexical_weight=1.0,
        dense_weight=1.0,
        structured_weight=1.0,
        candidate_k=80,
        rrf_k=80,
    ),
    "general": RetrievalPlan(
        use_lexical=True,
        use_dense=True,
        use_structured=False,
        lexical_weight=1.0,
        dense_weight=1.0,
        structured_weight=0.0,
        candidate_k=60,
        rrf_k=60,
    ),
}


def get_plan(intent: Intent) -> RetrievalPlan:
    """Return the retrieval plan for an intent. Always returns a plan."""
    return PLANS.get(intent, PLANS["general"])