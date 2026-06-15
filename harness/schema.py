"""Benchmark data structures for TikZ constraint-corruption experiments."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal


TaskType = Literal["text_to_tikz", "image_to_tikz", "revision"]


@dataclass(frozen=True)
class Constraint:
    """A single checkable requirement extracted from the task."""

    id: str
    layer: str
    description: str
    weight: float = 1.0
    required: bool = True
    evidence: str | None = None


@dataclass(frozen=True)
class TikzCase:
    """One benchmark case, independent of a concrete model run."""

    case_id: str
    slug: str
    title: str
    category: str
    task_type: TaskType
    prompt: str
    source_url: str
    target_path: Path | None = None
    target_url: str | None = None
    previous_tikz_path: Path | None = None
    revision_instruction: str | None = None
    difficulty_tags: tuple[str, ...] = ()
    target_constraints: tuple[Constraint, ...] = ()
    unchanged_constraints: tuple[Constraint, ...] = ()
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any], root: Path) -> "TikzCase":
        """Create a case from JSON while resolving project-relative paths."""

        def resolve_path(value: str | None) -> Path | None:
            if not value:
                return None
            path = Path(value)
            return path if path.is_absolute() else root / path

        def load_constraints(key: str) -> tuple[Constraint, ...]:
            return tuple(Constraint(**item) for item in data.get(key, []))

        return cls(
            case_id=data["case_id"],
            slug=data["slug"],
            title=data["title"],
            category=data["category"],
            task_type=data["task_type"],
            prompt=data["prompt"],
            source_url=data["source_url"],
            target_path=resolve_path(data.get("target_path")),
            target_url=data.get("target_url"),
            previous_tikz_path=resolve_path(data.get("previous_tikz_path")),
            revision_instruction=data.get("revision_instruction"),
            difficulty_tags=tuple(data.get("difficulty_tags", [])),
            target_constraints=load_constraints("target_constraints"),
            unchanged_constraints=load_constraints("unchanged_constraints"),
            metadata=data.get("metadata", {}),
        )


@dataclass(frozen=True)
class VerificationResult:
    """Constraint-level verification summary for one generated artifact."""

    case_id: str
    method: str
    satisfied: list[str]
    violated: list[str]
    unchanged_satisfied: list[str] = field(default_factory=list)
    unchanged_violated: list[str] = field(default_factory=list)

    @property
    def csr(self) -> float:
        total = len(self.satisfied) + len(self.violated)
        return len(self.satisfied) / total if total else 1.0

    @property
    def rpr(self) -> float | None:
        total = len(self.unchanged_satisfied) + len(self.unchanged_violated)
        if total == 0:
            return None
        return len(self.unchanged_satisfied) / total

    def to_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "method": self.method,
            "satisfied": self.satisfied,
            "violated": self.violated,
            "unchanged_satisfied": self.unchanged_satisfied,
            "unchanged_violated": self.unchanged_violated,
            "csr": round(self.csr, 4),
            "rpr": None if self.rpr is None else round(self.rpr, 4),
        }
