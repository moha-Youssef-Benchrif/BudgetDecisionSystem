"""Optimization result model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from backend.optimizers.item import Item


@dataclass(slots=True)
class OptimizationResult:
    selected_items: list[Item] = field(default_factory=list)
    total_value: float = 0.0
    total_weight: float = 0.0
    algorithm: str | None = None
    pareto_front: list[dict[str, Any]] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def total_items(self) -> int:
        return len(self.selected_items)

    @property
    def is_empty(self) -> bool:
        return not self.selected_items

    @staticmethod
    def _item_to_dict(item: Item) -> dict[str, Any]:
        return {
            "id": item.id,
            "weight": item.weight,
            "value": item.value,
            "raw_value": item.raw_value,
            "risk": item.risk,
            "ratio": item.ratio,
        }

    def to_dict(self) -> dict[str, Any]:
        serialized_front: list[dict[str, Any]] = []
        for solution in self.pareto_front:
            serialized = dict(solution)
            serialized["selected_items"] = [
                self._item_to_dict(item)
                for item in solution.get("selected_items", [])
            ]
            serialized_front.append(serialized)

        metadata = {
            key: value
            for key, value in self.metadata.items()
            if key not in {"simulated_values", "simulated_weights"}
        }

        return {
            "algorithm": self.algorithm,
            "selected_items": [
                self._item_to_dict(item) for item in self.selected_items
            ],
            "total_items": self.total_items,
            "total_value": self.total_value,
            "total_weight": self.total_weight,
            "pareto_front": serialized_front,
            "metadata": metadata,
        }
