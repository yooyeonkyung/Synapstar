import pytest

from app.core.config import get_settings
from app.db.models import MASTERY_STATUSES
from app.domain.graph import (
    Cluster,
    ConceptSpec,
    DomainGraph,
    GraphValidationError,
    load_graph,
    validate_graph,
)
from app.domain.mock import SAMPLE_TARGET_CONCEPTS, generate_mock_mastery


def _graph(*concepts: ConceptSpec) -> DomainGraph:
    return DomainGraph(
        domain="t", title="t", clusters=[Cluster(id="c", name="C")], concepts=list(concepts)
    )


def _c(
    cid: str, *prereqs: str, cluster: str = "c", level: str = "topic", parent: str | None = None
) -> ConceptSpec:
    return ConceptSpec(
        id=cid,
        name=cid,
        definition="",
        cluster=cluster,
        level=level,
        parent=parent,
        prerequisites=list(prereqs),
    )


def test_domain_file_is_valid():
    graph = load_graph(get_settings().domain_path)
    assert 30 <= len(graph.concepts) <= 50


def test_duplicate_ids_rejected():
    with pytest.raises(GraphValidationError, match="Duplicate"):
        validate_graph(_graph(_c("a"), _c("a")))


def test_missing_prerequisite_rejected():
    with pytest.raises(GraphValidationError, match="unknown prerequisites"):
        validate_graph(_graph(_c("a", "ghost")))


def test_unknown_cluster_rejected():
    with pytest.raises(GraphValidationError, match="unknown cluster"):
        validate_graph(_graph(_c("a", cluster="nope")))


def test_cycle_rejected():
    with pytest.raises(GraphValidationError, match="Cycle"):
        validate_graph(_graph(_c("a", "c"), _c("b", "a"), _c("c", "b")))


def test_mock_mastery_covers_every_status():
    graph = load_graph(get_settings().domain_path)
    mastery = generate_mock_mastery(graph)
    assert set(mastery) == {c.id for c in graph.concepts}
    assert {s for _, s in mastery.values()} == set(MASTERY_STATUSES)
    assert all(0.0 <= p <= 1.0 for p, _ in mastery.values())


def test_sample_target_concepts_exist():
    ids = {c.id for c in load_graph(get_settings().domain_path).concepts}
    assert set(SAMPLE_TARGET_CONCEPTS) <= ids


def test_subtopic_needs_topic_parent():
    with pytest.raises(GraphValidationError, match="needs a topic"):
        validate_graph(_graph(_c("a"), _c("b", level="subtopic")))
    with pytest.raises(GraphValidationError, match="needs a topic"):
        validate_graph(
            _graph(_c("a", level="subtopic", parent="x"), _c("x", level="subtopic", parent="a"))
        )


def test_topic_cannot_have_parent():
    with pytest.raises(GraphValidationError, match="cannot have a parent"):
        validate_graph(_graph(_c("a"), _c("b", parent="a")))
