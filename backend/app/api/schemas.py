from datetime import datetime

from pydantic import BaseModel


class ClusterOut(BaseModel):
    id: str
    name: str


class ConceptOut(BaseModel):
    id: str
    name: str
    definition: str
    cluster: str
    level: str
    parent: str | None
    prerequisites: list[str]


class EdgeOut(BaseModel):
    source: str  # prerequisite
    target: str  # dependent concept


class GraphOut(BaseModel):
    clusters: list[ClusterOut]
    concepts: list[ConceptOut]
    edges: list[EdgeOut]


class TargetSummary(BaseModel):
    id: int
    type: str
    title: str
    concept_count: int


class TargetConceptOut(BaseModel):
    concept_id: str
    importance_weight: float


class TargetDetail(BaseModel):
    id: int
    type: str
    title: str
    concepts: list[TargetConceptOut]


class MasteryOut(BaseModel):
    concept_id: str
    p_known: float
    status: str
    last_updated: datetime
