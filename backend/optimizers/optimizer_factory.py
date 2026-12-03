"""Factory for portfolio optimizers."""

from __future__ import annotations

from typing import Type

from backend.optimizers.algorithms.greedy import GreedyOptimizer
from backend.optimizers.algorithms.knapsack import KnapsackOptimizer
from backend.optimizers.algorithms.monte_carlo import MonteCarloOptimizer
from backend.optimizers.algorithms.pareto import ParetoOptimizer
from backend.optimizers.base_optimizer import BaseOptimizer
from backend.optimizers.exceptions import InvalidInputError


class OptimizerFactory:
    """Create optimizer instances from stable public names."""

    _OPTIMIZERS: dict[str, Type[BaseOptimizer]] = {
        "knapsack": KnapsackOptimizer,
        "greedy": GreedyOptimizer,
        "pareto": ParetoOptimizer,
        "monte_carlo": MonteCarloOptimizer,
    }

    @classmethod
    def create(cls, optimizer_name: str) -> BaseOptimizer:
        if not isinstance(optimizer_name, str):
            raise InvalidInputError("Le nom de l'optimiseur doit être une chaîne.")
        normalized = optimizer_name.strip().lower()
        optimizer_class = cls._OPTIMIZERS.get(normalized)
        if optimizer_class is None:
            available = ", ".join(cls.available_optimizers())
            raise InvalidInputError(
                f"Optimiseur inconnu : '{optimizer_name}'. Disponibles : {available}."
            )
        return optimizer_class()

    @classmethod
    def register(cls, name: str, optimizer_class: Type[BaseOptimizer]) -> None:
        normalized = name.strip().lower() if isinstance(name, str) else ""
        if not normalized:
            raise InvalidInputError("Le nom de l'optimiseur est obligatoire.")
        if not isinstance(optimizer_class, type) or not issubclass(
            optimizer_class,
            BaseOptimizer,
        ):
            raise TypeError("optimizer_class doit hériter de BaseOptimizer.")
        cls._OPTIMIZERS[normalized] = optimizer_class

    @classmethod
    def available_optimizers(cls) -> list[str]:
        return sorted(cls._OPTIMIZERS)
