"""Mock mastery for developing the constellation view before the diagnostic agent exists."""

import random

from app.db.models import MASTERY_STATUSES
from app.domain.graph import DomainGraph

P_INIT = 0.3


def _depths(graph: DomainGraph) -> dict[str, int]:
    prereqs = {c.id: c.prerequisites for c in graph.concepts}
    memo: dict[str, int] = {}

    def depth(cid: str) -> int:
        if cid not in memo:
            memo[cid] = 1 + max((depth(p) for p in prereqs[cid]), default=-1)
        return memo[cid]

    return {cid: depth(cid) for cid in prereqs}


def generate_mock_mastery(graph: DomainGraph, seed: int = 7) -> dict[str, tuple[float, str]]:
    """Return {concept_id: (p_known, status)}. Foundations tend to be known, deep concepts less so.

    Every status appears at least once so all rendering rules can be checked on screen.
    """
    rng = random.Random(seed)
    depths = _depths(graph)
    result: dict[str, tuple[float, str]] = {}
    for c in graph.concepts:
        base = min(max(1.0 - 0.13 * depths[c.id] + rng.uniform(-0.25, 0.25), 0.03), 0.98)
        r = rng.random()
        if r < 0.15:
            result[c.id] = (P_INIT, "not_assessed")
        elif r < 0.25:
            result[c.id] = (round(rng.uniform(0.05, 0.3), 3), "misconception")
        elif base >= 0.55:
            result[c.id] = (round(base, 3), "hidden" if rng.random() < 0.3 else "known")
        else:
            result[c.id] = (round(base, 3), "unknown")

    # Guarantee coverage of every status.
    ids = [c.id for c in graph.concepts]
    for status in MASTERY_STATUSES:
        if not any(s == status for _, s in result.values()):
            cid = rng.choice(ids)
            p = {"known": 0.9, "hidden": 0.7, "unknown": 0.15, "misconception": 0.1}.get(
                status, P_INIT
            )
            result[cid] = (p, status)
    return result


SAMPLE_TARGET_TITLE = "Sample: Classification basics"
SAMPLE_TARGET_CONCEPTS = [
    "probability_basics",
    "log_loss_cross_entropy",
    "supervised_learning",
    "confusion_matrix",
    "classification_metrics",
    "roc_auc",
    "sigmoid",
    "logistic_regression",
    "decision_boundary",
    "softmax_multiclass",
    "entropy",
    "information_gain",
    "gini_impurity",
    "decision_tree",
    "bayes_theorem",
    "conditional_probability",
    "conditional_independence",
    "naive_bayes",
]
