"""Bayesian Knowledge Tracing update (brief §10)."""

from dataclasses import dataclass

from app.engine.config import DEFAULT_CONFIG, EngineConfig
from app.engine.types import Verdict


@dataclass(frozen=True)
class BktParams:
    p_init: float
    p_learn: float
    p_guess: float
    p_slip: float

    @classmethod
    def default(cls, cfg: EngineConfig = DEFAULT_CONFIG) -> "BktParams":
        return cls(cfg.p_init, cfg.p_learn, cfg.p_guess, cfg.p_slip)


def posterior(p: float, correct: bool, params: BktParams) -> float:
    """P(L | observation) for a binary observation."""
    if correct:
        num = p * (1 - params.p_slip)
        den = num + (1 - p) * params.p_guess
    else:
        num = p * params.p_slip
        den = num + (1 - p) * (1 - params.p_guess)
    return num / den if den > 0 else p


def update(
    p: float, verdict: Verdict, params: BktParams, cfg: EngineConfig = DEFAULT_CONFIG
) -> float:
    """Posterior after one graded answer, followed by the learning transition."""
    if verdict is Verdict.CORRECT:
        post = posterior(p, True, params)
    elif verdict is Verdict.INCORRECT:
        post = posterior(p, False, params)
    else:  # partial credit leans toward incorrect
        w = cfg.partial_weight
        post = w * posterior(p, True, params) + (1 - w) * posterior(p, False, params)
    return post + (1 - post) * params.p_learn
