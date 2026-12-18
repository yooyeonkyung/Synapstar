from fastapi import APIRouter, HTTPException
from sqlalchemy import func, select

from app.api.schemas import (
    ClusterOut,
    ConceptOut,
    EdgeOut,
    GraphOut,
    MasteryOut,
    TargetConceptOut,
    TargetDetail,
    TargetSummary,
)
from app.core.config import get_settings
from app.db.models import Concept, ConceptEdge, LearnerMastery, Target, TargetConcept, User
from app.db.session import DbSession
from app.domain.graph import load_graph

router = APIRouter()


@router.get("/graph", response_model=GraphOut)
def get_graph(db: DbSession) -> GraphOut:
    concepts = db.scalars(select(Concept).order_by(Concept.cluster, Concept.id)).all()
    edges = db.scalars(select(ConceptEdge)).all()
    prereqs: dict[str, list[str]] = {c.id: [] for c in concepts}
    for e in edges:
        prereqs[e.concept_id].append(e.prereq_id)
    # Cluster display names come from the domain file (no clusters table yet).
    clusters = load_graph(get_settings().domain_path).clusters
    return GraphOut(
        clusters=[ClusterOut(id=c.id, name=c.name) for c in clusters],
        concepts=[
            ConceptOut(
                id=c.id,
                name=c.name,
                definition=c.definition,
                cluster=c.cluster,
                level=c.level,
                parent=c.parent_id,
                prerequisites=sorted(prereqs[c.id]),
            )
            for c in concepts
        ],
        edges=[EdgeOut(source=e.prereq_id, target=e.concept_id) for e in edges],
    )


@router.get("/targets", response_model=list[TargetSummary])
def list_targets(db: DbSession) -> list[TargetSummary]:
    rows = db.execute(
        select(Target, func.count(TargetConcept.concept_id))
        .outerjoin(TargetConcept)
        .group_by(Target.id)
        .order_by(Target.id)
    ).all()
    return [TargetSummary(id=t.id, type=t.type, title=t.title, concept_count=n) for t, n in rows]


@router.get("/targets/{target_id}", response_model=TargetDetail)
def get_target(target_id: int, db: DbSession) -> TargetDetail:
    target = db.get(Target, target_id)
    if target is None:
        raise HTTPException(404, "Target not found")
    tcs = db.scalars(select(TargetConcept).where(TargetConcept.target_id == target_id)).all()
    return TargetDetail(
        id=target.id,
        type=target.type,
        title=target.title,
        concepts=[
            TargetConceptOut(concept_id=tc.concept_id, importance_weight=tc.importance_weight)
            for tc in tcs
        ],
    )


@router.get("/users/{user_id}/mastery", response_model=list[MasteryOut])
def get_mastery(user_id: int, db: DbSession) -> list[MasteryOut]:
    if db.get(User, user_id) is None:
        raise HTTPException(404, "User not found")
    rows = db.scalars(select(LearnerMastery).where(LearnerMastery.user_id == user_id)).all()
    return [
        MasteryOut(
            concept_id=m.concept_id,
            p_known=m.p_known,
            status=m.status,
            last_updated=m.last_updated,
        )
        for m in rows
    ]
