from dataclasses import dataclass, field
from enum import Enum


class Verdict(str, Enum):
    CORRECT = "correct"
    PARTIAL = "partial"
    INCORRECT = "incorrect"


@dataclass(frozen=True)
class ConceptGraph:
    """Lightweight view of the domain graph for the engine."""

    prereqs: dict[str, tuple[str, ...]]
    level: dict[str, str]  # topic | subtopic
    parent: dict[str, str | None]
    dependents: dict[str, tuple[str, ...]] = field(default_factory=dict)
    subtopics: dict[str, tuple[str, ...]] = field(default_factory=dict)

    @classmethod
    def build(
        cls,
        prereqs: dict[str, list[str]],
        level: dict[str, str],
        parent: dict[str, str | None],
    ) -> "ConceptGraph":
        dependents: dict[str, list[str]] = {c: [] for c in prereqs}
        subtopics: dict[str, list[str]] = {c: [] for c in prereqs}
        for c, ps in prereqs.items():
            for p in ps:
                dependents[p].append(c)
            if parent.get(c):
                subtopics[parent[c]].append(c)
        return cls(
            prereqs={c: tuple(sorted(ps)) for c, ps in prereqs.items()},
            level=dict(level),
            parent=dict(parent),
            dependents={c: tuple(sorted(ds)) for c, ds in dependents.items()},
            subtopics={c: tuple(sorted(ss)) for c, ss in subtopics.items()},
        )

    @property
    def concepts(self) -> list[str]:
        return sorted(self.prereqs)
