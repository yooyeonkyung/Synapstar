"""Per-concept grading rubrics (data/rubrics/<concept_id>.json)."""

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class KeyPoint(BaseModel):
    id: str
    text: str


class Misconception(BaseModel):
    tag: str
    description: str


class ExampleQuestions(BaseModel):
    definition: str
    application: str
    misconception: str


class Rubric(BaseModel):
    concept_id: str
    status: Literal["draft", "reviewed"]
    key_points: list[KeyPoint] = Field(min_length=2)
    acceptable_variations: list[str] = []
    misconceptions: list[Misconception] = []
    example_questions: ExampleQuestions

    @model_validator(mode="after")
    def _unique_ids(self) -> "Rubric":
        for label, ids in (
            ("key point id", [k.id for k in self.key_points]),
            ("misconception tag", [m.tag for m in self.misconceptions]),
        ):
            if len(ids) != len(set(ids)):
                raise ValueError(f"{self.concept_id}: duplicate {label}")
        return self


def load_rubrics(directory: Path) -> dict[str, Rubric]:
    rubrics = {}
    for path in sorted(directory.glob("*.json")):
        rubric = Rubric.model_validate_json(path.read_text(encoding="utf-8"))
        if rubric.concept_id != path.stem:
            raise ValueError(f"{path.name}: concept_id '{rubric.concept_id}' must match file name")
        rubrics[rubric.concept_id] = rubric
    return rubrics
