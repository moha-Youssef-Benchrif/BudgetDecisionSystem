"""Lightweight item consumed by portfolio optimizers."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class Item:
    """Optimization representation of a project."""

    id: str
    weight: float
    value: float
    raw_value: float = 0.0
    risk: float = 0.0

    @property
    def ratio(self) -> float:
        if self.weight == 0:
            return float("inf") if self.value > 0 else 0.0
        return self.value / self.weight
