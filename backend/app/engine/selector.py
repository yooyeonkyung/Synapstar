"""Top-down choice of the next concept to diagnose."""

from dataclasses import dataclass, field

from app.engine.config import DEFAULT_CONFIG, EngineConfig
from app.engine.types import ConceptGraph, Verdict


@dataclass
class SelectionState:
    asked: dict[str, int] = field(default_factory=dict)  # concept -> times asked
    focus: list[str] = field(default_factory=list)  # stack of concepts being drilled into
    questions_asked: int = 0


def uncertainty(p: float) -> float:
    """1 at p = 0.5, 0 at p = 0 or 1."""
    return 1 - 2 * abs(p - 0.5)


def is_resolved(p: float, cfg: EngineConfig = DEFAULT_CONFIG) -> bool:
    return p <= cfg.low or p >= cfg.high


def coverage(graph: ConceptGraph, concept: str) -> int:
    """How many concepts this one builds on: all prerequisites (transitively) plus subtopics."""
    seen: set[str] = set()
    stack = [*graph.prereqs[concept], *graph.subtopics.get(concept, ())]
    while stack:
        c = stack.pop()
        if c not in seen:
            seen.add(c)
            stack.extend(graph.prereqs[c])
    return len(seen)


def record_answer(
    state: SelectionState, concept: str, verdict: Verdict, cfg: EngineConfig = DEFAULT_CONFIG
) -> None:
    """Update selection state after a graded answer.

    A topic or concept that was not fully correct becomes the focus, so the next
    questions drill into its subtopics and prerequisites to find where it breaks.
    """
    state.asked[concept] = state.asked.get(concept, 0) + 1
    state.questions_asked += 1
    if (
        verdict is not Verdict.CORRECT
        and concept not in state.focus
        and len(state.focus) < cfg.max_drill_depth
    ):
        state.focus.append(concept)


def select_next(
    graph: ConceptGraph,
    mastery: dict[str, float],
    target: dict[str, float],  # concept -> importance weight
    state: SelectionState,
    cfg: EngineConfig = DEFAULT_CONFIG,
) -> str | None:
    """Return the next concept to ask, or None when nothing useful is left."""

    def askable(c: str) -> bool:
        return not is_resolved(mastery[c], cfg) and state.asked.get(c, 0) < cfg.max_asks_per_concept

    def best(cands: list[str]) -> str:
        # Highest importance-weighted uncertainty; ties go to the concept that covers more
        # of the graph (the "bigger" one), then to the smaller id for determinism.
        return min(
            cands,
            key=lambda c: (-target.get(c, 0.5) * uncertainty(mastery[c]), -coverage(graph, c), c),
        )

    # 1. Drill down: subtopics and direct prerequisites of the most recent focus.
    for top in reversed(state.focus):
        parts = (*graph.subtopics.get(top, ()), *graph.prereqs[top])
        unasked = [c for c in parts if c not in state.asked and askable(c)]
        if unasked:
            return best(unasked)

    # 2. Big concepts first: target topics not asked yet.
    topics = [
        c for c in target if graph.level[c] == "topic" and c not in state.asked and askable(c)
    ]
    if topics:
        return best(topics)

    # 3. Remaining uncertain target concepts.
    rest = [c for c in target if askable(c)]
    return best(rest) if rest else None
