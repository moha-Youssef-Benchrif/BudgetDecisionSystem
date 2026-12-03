"""Domain model for an investment project."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class Project:
    """A candidate project in the investment portfolio."""

    project_id: str
    name: str
    approach: str
    cost: float
    margin: float
    risk: float
    operational_load: float = 0.0

    def __post_init__(self) -> None:
        self.project_id = str(self.project_id).strip()
        self.name = str(self.name).strip()
        self.approach = str(self.approach).strip()
        self.cost = float(self.cost)
        self.margin = float(self.margin)
        self.risk = float(self.risk)
        self.operational_load = float(self.operational_load)

    @property
    def profitability(self) -> float:
        """Return the expected margin-to-cost ratio."""
        return self.margin / self.cost if self.cost > 0 else 0.0

    def to_dict(self) -> dict[str, object]:
        """Convert the project to a JSON-serializable dictionary."""
        return {
            "project_id": self.project_id,
            "name": self.name,
            "approach": self.approach,
            "cost": self.cost,
            "margin": self.margin,
            "risk": self.risk,
            "operational_load": self.operational_load,
        }
