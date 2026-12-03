from itertools import combinations
import random

from backend.optimizers.algorithms.knapsack import KnapsackOptimizer
from backend.optimizers.item import Item


def brute_force(items: list[Item], capacity: float) -> float:
    best = 0.0
    for size in range(len(items) + 1):
        for combo in combinations(items, size):
            if sum(item.weight for item in combo) <= capacity:
                best = max(best, sum(item.value for item in combo))
    return best


def test_sparse_knapsack_matches_bruteforce():
    rng = random.Random(42)
    optimizer = KnapsackOptimizer()

    for _ in range(40):
        items = [
            Item(str(index), rng.randint(1, 20), rng.randint(1, 35))
            for index in range(8)
        ]
        capacity = rng.randint(15, 55)
        result = optimizer.optimize(items, capacity)
        assert result.total_value == brute_force(items, capacity)
        assert result.total_weight <= capacity
