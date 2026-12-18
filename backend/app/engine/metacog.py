"""Confidence × correctness classification (brief F3)."""

from app.engine.config import DEFAULT_CONFIG, EngineConfig
from app.engine.types import Verdict


def classify(confidence: int, verdict: Verdict, cfg: EngineConfig = DEFAULT_CONFIG) -> str:
    """Return known | misconception (illusion) | hidden | unknown.

    Confidence 4-5 is confident; 1-3 is not (unsure leans toward "don't know").
    Partial answers count as incorrect, matching the strict partial-credit rule.
    """
    if not 1 <= confidence <= 5:
        raise ValueError("confidence must be 1-5")
    confident = confidence >= cfg.confident_min
    correct = verdict is Verdict.CORRECT
    if confident:
        return "known" if correct else "misconception"
    return "hidden" if correct else "unknown"


def inferred_status(p: float, cfg: EngineConfig = DEFAULT_CONFIG) -> str:
    """Status for a concept never asked directly; only clear inferences change it."""
    if p >= cfg.high:
        return "known"
    if p <= cfg.low:
        return "unknown"
    return "not_assessed"
