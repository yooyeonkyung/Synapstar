"""Stopping rule for a diagnosis session."""

from app.engine.config import DEFAULT_CONFIG, EngineConfig
from app.engine.selector import SelectionState, is_resolved


def should_stop(
    mastery: dict[str, float],
    target: dict[str, float],
    state: SelectionState,
    next_concept: str | None,
    cfg: EngineConfig = DEFAULT_CONFIG,
) -> tuple[bool, str]:
    """Return (stop, reason)."""
    if state.questions_asked >= cfg.max_questions:
        return True, "question_limit"
    if all(is_resolved(mastery[c], cfg) for c in target):
        return True, "all_resolved"
    if next_concept is None:
        return True, "nothing_left_to_ask"
    return False, ""
