from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# learner_mastery.status values
MASTERY_STATUSES = ("not_assessed", "known", "hidden", "unknown", "misconception")


class Base(DeclarativeBase):
    pass


class Concept(Base):
    __tablename__ = "concepts"
    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    definition: Mapped[str] = mapped_column(Text)
    cluster: Mapped[str] = mapped_column(String(100))
    level: Mapped[str] = mapped_column(
        String(20), default="subtopic", server_default="subtopic"
    )  # topic | subtopic
    parent_id: Mapped[str | None] = mapped_column(ForeignKey("concepts.id", ondelete="SET NULL"))
    source_refs: Mapped[list] = mapped_column(JSON, default=list)


class ConceptEdge(Base):
    """prereq_id -> concept_id"""

    __tablename__ = "concept_edges"
    prereq_id: Mapped[str] = mapped_column(
        ForeignKey("concepts.id", ondelete="CASCADE"), primary_key=True
    )
    concept_id: Mapped[str] = mapped_column(
        ForeignKey("concepts.id", ondelete="CASCADE"), primary_key=True
    )


class Target(Base):
    __tablename__ = "targets"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    type: Mapped[str] = mapped_column(String(20))  # course | jd
    title: Mapped[str] = mapped_column(String(300), unique=True)
    raw_text: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class TargetConcept(Base):
    __tablename__ = "target_concepts"
    target_id: Mapped[int] = mapped_column(
        ForeignKey("targets.id", ondelete="CASCADE"), primary_key=True
    )
    concept_id: Mapped[str] = mapped_column(
        ForeignKey("concepts.id", ondelete="CASCADE"), primary_key=True
    )
    importance_weight: Mapped[float] = mapped_column(Float, default=1.0)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100))


class LearnerMastery(Base):
    __tablename__ = "learner_mastery"
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    concept_id: Mapped[str] = mapped_column(
        ForeignKey("concepts.id", ondelete="CASCADE"), primary_key=True
    )
    p_known: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(20), default="not_assessed")
    last_updated: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class BktParams(Base):
    __tablename__ = "bkt_params"
    concept_id: Mapped[str] = mapped_column(
        ForeignKey("concepts.id", ondelete="CASCADE"), primary_key=True
    )
    p_init: Mapped[float] = mapped_column(Float, default=0.3)
    p_learn: Mapped[float] = mapped_column(Float, default=0.0)
    p_guess: Mapped[float] = mapped_column(Float, default=0.2)
    p_slip: Mapped[float] = mapped_column(Float, default=0.1)
