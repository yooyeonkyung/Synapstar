"""Seed the database from the domain JSON.

    python -m app.scripts.seed          # concepts, edges, course target, default user
    python -m app.scripts.seed --mock   # + mock mastery and a sample target (dev only)

Concepts are upserted; edges and the course target's concepts are rebuilt from the JSON.
Real mastery is never overwritten unless --mock is given.
"""

import argparse

from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import (
    BktParams,
    Concept,
    ConceptEdge,
    LearnerMastery,
    Target,
    TargetConcept,
    User,
)
from app.db.session import SessionLocal
from app.domain.graph import DomainGraph, load_graph
from app.domain.mock import (
    P_INIT,
    SAMPLE_TARGET_CONCEPTS,
    SAMPLE_TARGET_TITLE,
    generate_mock_mastery,
)

DEFAULT_USER_ID = 1


def _upsert_target(db: Session, title: str, concept_ids: list[str]) -> Target:
    target = db.scalar(select(Target).where(Target.title == title))
    if target is None:
        target = Target(type="course", title=title)
        db.add(target)
        db.flush()
    db.execute(delete(TargetConcept).where(TargetConcept.target_id == target.id))
    db.add_all(TargetConcept(target_id=target.id, concept_id=cid) for cid in concept_ids)
    return target


def seed(db: Session, graph: DomainGraph, mock: bool = False) -> None:
    for c in graph.concepts:
        values = {
            "name": c.name,
            "definition": c.definition,
            "cluster": c.cluster,
            "level": c.level,
        }
        db.execute(
            insert(Concept)
            .values(id=c.id, source_refs=[], **values)
            .on_conflict_do_update(index_elements=[Concept.id], set_=values)
        )
        db.execute(insert(BktParams).values(concept_id=c.id).on_conflict_do_nothing())
    # Parents are set after every concept exists (self-referencing FK).
    for c in graph.concepts:
        db.execute(update(Concept).where(Concept.id == c.id).values(parent_id=c.parent))

    db.execute(delete(ConceptEdge))
    db.add_all(
        ConceptEdge(prereq_id=p, concept_id=c.id) for c in graph.concepts for p in c.prerequisites
    )

    _upsert_target(db, graph.title, [c.id for c in graph.concepts])

    db.execute(insert(User).values(id=DEFAULT_USER_ID, name="default").on_conflict_do_nothing())
    for c in graph.concepts:
        db.execute(
            insert(LearnerMastery)
            .values(user_id=DEFAULT_USER_ID, concept_id=c.id, p_known=P_INIT, status="not_assessed")
            .on_conflict_do_nothing()
        )

    if mock:
        for cid, (p, status) in generate_mock_mastery(graph).items():
            db.execute(
                insert(LearnerMastery)
                .values(user_id=DEFAULT_USER_ID, concept_id=cid, p_known=p, status=status)
                .on_conflict_do_update(
                    index_elements=[LearnerMastery.user_id, LearnerMastery.concept_id],
                    set_={"p_known": p, "status": status},
                )
            )
        _upsert_target(db, SAMPLE_TARGET_TITLE, SAMPLE_TARGET_CONCEPTS)

    db.commit()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mock", action="store_true", help="add mock mastery and a sample target")
    args = parser.parse_args()
    graph = load_graph(get_settings().domain_path)
    with SessionLocal() as db:
        seed(db, graph, mock=args.mock)
    print(f"Seeded {len(graph.concepts)} concepts" + (" with mock mastery" if args.mock else ""))


if __name__ == "__main__":
    main()
