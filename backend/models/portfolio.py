"""Portfolio domain model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterator

from backend.models.project import Project


@dataclass(slots=True)
class Portfolio:
    """A collection of candidate investment projects."""

    projects: list[Project] = field(default_factory=list)

    def add_project(self, project: Project) -> None:
        self.projects.append(project)

    def remove_project(self, project_id: str) -> None:
        normalized = project_id.strip().casefold()
        self.projects = [
            project
            for project in self.projects
            if project.project_id.casefold() != normalized
        ]

    def get_project(self, project_id: str) -> Project | None:
        normalized = project_id.strip().casefold()
        return next(
            (
                project
                for project in self.projects
                if project.project_id.casefold() == normalized
            ),
            None,
        )

    @property
    def total_cost(self) -> float:
        return sum(project.cost for project in self.projects)

    @property
    def total_margin(self) -> float:
        return sum(project.margin for project in self.projects)

    @property
    def total_risk(self) -> float:
        return sum(project.risk for project in self.projects)

    @property
    def average_risk(self) -> float:
        return self.total_risk / len(self.projects) if self.projects else 0.0

    @property
    def total_operational_load(self) -> float:
        return sum(project.operational_load for project in self.projects)

    def clear(self) -> None:
        self.projects.clear()

    def __len__(self) -> int:
        return len(self.projects)

    def __iter__(self) -> Iterator[Project]:
        return iter(self.projects)
