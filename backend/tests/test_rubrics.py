from app.core.config import get_settings
from app.domain.graph import load_graph
from app.domain.rubric import load_rubrics


def test_rubrics_are_valid_and_match_concepts():
    settings = get_settings()
    concepts = {c.id: c for c in load_graph(settings.domain_path).concepts}
    rubrics = load_rubrics(settings.data_dir / "rubrics")
    assert rubrics, "no rubrics found"
    assert set(rubrics) <= set(concepts)


def test_every_topic_has_a_rubric():
    settings = get_settings()
    topics = {c.id for c in load_graph(settings.domain_path).concepts if c.level == "topic"}
    assert topics <= set(load_rubrics(settings.data_dir / "rubrics"))
