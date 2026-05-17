"""Random input generator for Subset Sum experiments.

Weights sampled from a very small range (e.g. ``max_val=100``) make many subset
sums collide after merging duplicates. The iterative exact algorithm's work is
roughly proportional to the size of each reachable-sum list, so those instances
often look "easy" even for large ``n``. Larger ``max_val`` (on the order of
10^5–10^6 or more) spreads sums apart and better reflects worst-case-style
growth when benchmarking.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

_DEFAULT_MAX_VAL = 1_000_000


@dataclass(frozen=True)
class SubsetSumInstance:
    """Generated instance with the subset used to form the target."""

    numbers: list[int]
    target: int
    guaranteed_subset: list[int]


def generate(
    n: int,
    max_val: int = _DEFAULT_MAX_VAL,
    seed: int | None = None,
    guaranteed_solution: bool = True,
) -> tuple[list[int], int]:
    """Return a random instance as (numbers, target)."""
    instance = generate_instance(n, max_val, seed, guaranteed_solution)
    return instance.numbers, instance.target


def generate_instance(
    n: int,
    max_val: int = _DEFAULT_MAX_VAL,
    seed: int | None = None,
    guaranteed_solution: bool = True,
) -> SubsetSumInstance:
    """Generate an instance and keep extra information for testing."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if max_val <= 0:
        raise ValueError("max_val must be a positive integer")

    rng = random.Random(seed)
    numbers = [rng.randint(1, max_val) for _ in range(n)]

    if not numbers:
        return SubsetSumInstance(numbers=[], target=0, guaranteed_subset=[])

    if guaranteed_solution:
        subset = [number for number in numbers if rng.choice([False, True])]
        if not subset:
            subset = [rng.choice(numbers)]
        target = sum(subset)
        return SubsetSumInstance(numbers=numbers, target=target, guaranteed_subset=subset)

    target = rng.randint(0, sum(numbers))
    return SubsetSumInstance(numbers=numbers, target=target, guaranteed_subset=[])


if __name__ == "__main__":
    nums, tgt = generate(n=5, max_val=20, seed=301)
    print("Numbers:", nums)
    print("Target:", tgt)
