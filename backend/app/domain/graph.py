"""Domain graph loading and validation (deterministic, no I/O beyond reading the JSON)."""

import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel


class Cluster(BaseModel):
    id: str
    name: str


class ConceptSpec(BaseModel):
    id: str
    name: str
    definition: str
    cluster: str
    level: Literal["topic", "subtopic"]
    parent: str | None = None  # the topic a subtopic belongs to
    prerequisites: list[str] = []


class DomainGraph(BaseModel):
    domain: str
    title: str
    clusters: list[Cluster]
    concepts: list[ConceptSpec]


class GraphValidationError(ValueError):
    pass


def validate_graph(graph: DomainGraph) -> None:
    """Raise GraphValidationError unless IDs are unique, references resolve, and the graph is a DAG."""
    ids = [c.id for c in graph.concepts]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        raise GraphValidationError(f"Duplicate concept ids: {sorted(dupes)}")

    cluster_ids = {c.id for c in graph.clusters}
    known = set(ids)
    for c in graph.concepts:
        if c.cluster not in cluster_ids:
            raise GraphValidationError(f"{c.id}: unknown cluster '{c.cluster}'")
        missing = [p for p in c.prerequisites if p not in known]
        if missing:
            raise GraphValidationError(f"{c.id}: unknown prerequisites {missing}")
        if c.id in c.prerequisites:
            raise GraphValidationError(f"{c.id}: lists itself as a prerequisite")

    levels = {c.id: c.level for c in graph.concepts}
    for c in graph.concepts:
        if c.level == "topic" and c.parent is not None:
            raise GraphValidationError(f"{c.id}: a topic cannot have a parent")
        if c.level == "subtopic" and levels.get(c.parent or "") != "topic":
            raise GraphValidationError(f"{c.id}: a subtopic needs a topic as parent")

    # Kahn's algorithm: every node must be removable, otherwise there is a cycle.
    indegree = {c.id: len(c.prerequisites) for c in graph.concepts}
    dependents: dict[str, list[str]] = {i: [] for i in ids}
    for c in graph.concepts:
        for p in c.prerequisites:
            dependents[p].append(c.id)
    queue = [i for i, d in indegree.items() if d == 0]
    visited = 0
    while queue:
        node = queue.pop()
        visited += 1
        for dep in dependents[node]:
            indegree[dep] -= 1
            if indegree[dep] == 0:
                queue.append(dep)
    if visited != len(ids):
        cyclic = sorted(i for i, d in indegree.items() if d > 0)
        raise GraphValidationError(f"Cycle detected among: {cyclic}")


def load_graph(path: Path) -> DomainGraph:
    graph = DomainGraph.model_validate(json.loads(path.read_text(encoding="utf-8")))
    validate_graph(graph)
    return graph


def to_engine_graph(graph: DomainGraph):
    """Adapter from the validated domain file to the engine's ConceptGraph."""
    from app.engine.types import ConceptGraph

    return ConceptGraph.build(
        prereqs={c.id: c.prerequisites for c in graph.concepts},
        level={c.id: c.level for c in graph.concepts},
        parent={c.id: c.parent for c in graph.concepts},
    )
