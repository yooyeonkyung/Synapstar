"""Knowledge-structure reasoning: propagation, outer fringe, topological order."""

import heapq
from dataclasses import dataclass

from app.engine.config import DEFAULT_CONFIG, EngineConfig
from app.engine.types import ConceptGraph


@dataclass(frozen=True)
class Change:
    concept_id: str
    before: float
    after: float
    reason: str  # e.g. "prereq_down:entropy", "subtopic_up:sigmoid"


def _pull(current: float, toward: float, strength: float) -> float:
    return current + strength * (toward - current)


def _walk(start: str, neighbours: dict[str, tuple[str, ...]], max_depth: int):
    """Breadth-first (node, depth) pairs reachable from start, excluding start."""
    seen = {start}
    frontier = [start]
    for depth in range(1, max_depth + 1):
        nxt = []
        for node in frontier:
            for n in neighbours.get(node, ()):
                if n not in seen:
                    seen.add(n)
                    nxt.append(n)
                    yield n, depth
        frontier = nxt


def propagate(
    graph: ConceptGraph,
    mastery: dict[str, float],
    source: str,
    observed: set[str],
    cfg: EngineConfig = DEFAULT_CONFIG,
) -> tuple[dict[str, float], list[Change]]:
    """Spread the evidence just recorded for `source` to related concepts.

    - Low source → dependents are pulled down (they rely on it).
    - High source → prerequisites are pulled up (it relies on them).
    - High topic → its subtopics are pulled up.
    - Any subtopic evidence pulls its topic up, capped, so knowing the parts
      never makes the whole look fully known.
    Prerequisite propagation never overrides concepts that were asked directly.
    Pulls are one-directional, so propagation can only move toward the evidence.
    """
    m = dict(mastery)
    changes: list[Change] = []
    p_src = m[source]

    def apply(cid: str, new: float, reason: str) -> None:
        if abs(new - m[cid]) > 1e-9:
            changes.append(Change(cid, m[cid], new, reason))
            m[cid] = new

    if p_src <= cfg.low:
        for cid, depth in _walk(source, graph.dependents, cfg.max_depth):
            if cid not in observed and m[cid] > p_src:
                s = cfg.prereq_strength * cfg.depth_decay ** (depth - 1)
                apply(cid, _pull(m[cid], p_src, s), f"prereq_down:{source}")

    if p_src >= cfg.high:
        for cid, depth in _walk(source, graph.prereqs, cfg.max_depth):
            if cid not in observed and m[cid] < p_src:
                s = cfg.prereq_strength * cfg.depth_decay ** (depth - 1)
                apply(cid, _pull(m[cid], p_src, s), f"dependent_up:{source}")
        if graph.level.get(source) == "topic":
            for cid in graph.subtopics.get(source, ()):
                if cid not in observed and m[cid] < p_src:
                    apply(cid, _pull(m[cid], p_src, cfg.topic_to_subtopic), f"topic_up:{source}")

    topic = graph.parent.get(source)
    if topic:
        target = min(p_src, cfg.topic_cap_from_subtopics)
        if m[topic] < target:
            apply(topic, _pull(m[topic], target, cfg.subtopic_to_topic), f"subtopic_up:{source}")

    return m, changes


def topological_order(graph: ConceptGraph, concepts: list[str] | None = None) -> list[str]:
    """Prerequisites before dependents; ties broken alphabetically for determinism."""
    nodes = set(concepts if concepts is not None else graph.concepts)
    indegree = {c: sum(1 for p in graph.prereqs[c] if p in nodes) for c in nodes}
    heap = [c for c, d in indegree.items() if d == 0]
    heapq.heapify(heap)
    order = []
    while heap:
        c = heapq.heappop(heap)
        order.append(c)
        for d in graph.dependents.get(c, ()):
            if d in nodes:
                indegree[d] -= 1
                if indegree[d] == 0:
                    heapq.heappush(heap, d)
    if len(order) != len(nodes):
        raise ValueError("graph has a cycle")
    return order


def outer_fringe(
    graph: ConceptGraph, mastery: dict[str, float], cfg: EngineConfig = DEFAULT_CONFIG
) -> list[str]:
    """Concepts not yet mastered whose prerequisites are all mastered: what to learn next."""
    return [
        c
        for c in topological_order(graph)
        if mastery[c] < cfg.high and all(mastery[p] >= cfg.high for p in graph.prereqs[c])
    ]
