"""FPTAS for the optimization version of Subset Sum.

This module follows the APPROX-SUBSET-SUM algorithm from CLRS Chapter 35.5.
The algorithm keeps sorted lists of reachable subset sums, but after every merge
it trims close values so that the list remains polynomially bounded.
"""

from __future__ import annotations

from brute_force import merge_lists


def _validate_input(
    numbers: list[int] | tuple[int, ...],
    target: int,
    epsilon: float,
) -> None:
    """Check that the instance matches the CLRS assumptions."""
    if target < 0:
        raise ValueError("target must be non-negative")
    if any(number <= 0 for number in numbers):
        raise ValueError("all numbers must be positive integers")
    if not 0 < epsilon < 1:
        raise ValueError("epsilon must satisfy 0 < epsilon < 1")


def trim(sorted_values: list[int], delta: float) -> list[int]:
    """Return TRIM(L, delta) from CLRS for a sorted list of integers.

    A value is kept only when it is larger than the last kept representative by
    a factor of more than 1 + delta. Removed values are represented by a smaller
    remaining value that is close enough for the approximation guarantee.
    """
    if not sorted_values:
        return []
    if delta <= 0:
        raise ValueError("delta must be positive")

    trimmed = [sorted_values[0]]
    last = sorted_values[0]

    for value in sorted_values[1:]:
        if value > last * (1 + delta):
            trimmed.append(value)
            last = value

    return trimmed


def merge_trim_and_prune(
    current: list[int],
    number: int,
    target: int,
    delta: float,
) -> list[int]:
    """Merge L and L + number, then apply TRIM and target pruning.

    This is a memory-conscious implementation of the CLRS lines
    MERGE-LISTS, TRIM, and removing values greater than t. It streams the two
    sorted lists in increasing order, so it produces the same final list without
    materializing the full merged list first.
    """
    result: list[int] = []
    i = 0
    j = 0
    last_kept: int | None = None
    last_seen: int | None = None

    while i < len(current) or j < len(current):
        left = current[i] if i < len(current) else None
        right = current[j] + number if j < len(current) else None

        if right is None or (left is not None and left < right):
            value = left
            i += 1
        elif left is None or right < left:
            value = right
            j += 1
        else:
            value = left
            i += 1
            j += 1

        if value is None:
            continue
        if value == last_seen:
            continue
        last_seen = value

        if value > target:
            break
        if last_kept is None or value > last_kept * (1 + delta):
            result.append(value)
            last_kept = value

    return result


def approximate_sum_lists(
    numbers: list[int] | tuple[int, ...],
    target: int,
    epsilon: float = 0.1,
) -> list[list[int]]:
    """Build the trimmed lists L_0, L_1, ..., L_n used by the FPTAS."""
    _validate_input(numbers, target, epsilon)

    if not numbers:
        return [[0]]

    delta = epsilon / (2 * len(numbers))
    lists = [[0]]
    current = [0]

    for number in numbers:
        current = merge_trim_and_prune(current, number, target, delta)
        lists.append(current)

    return lists


def approx_subset_sum(
    numbers: list[int] | tuple[int, ...],
    target: int,
    epsilon: float = 0.1,
) -> int:
    """Return a subset sum within a factor of 1 + epsilon of the optimum.

    The returned value is always a feasible subset sum, meaning it is produced by
    some subset of the input numbers and never exceeds the target.
    """
    return approximate_sum_lists(numbers, target, epsilon)[-1][-1]


def quality_ratio(
    approximate_value: int,
    optimum: int,
) -> float:
    """Return approximate_value / optimum for quality experiments."""
    if optimum == 0:
        return 1.0 if approximate_value == 0 else 0.0
    return approximate_value / optimum


def solve(
    numbers: list[int] | tuple[int, ...],
    target: int,
    epsilon: float = 0.1,
) -> int:
    """Alias for the heuristic solver."""
    return approx_subset_sum(numbers, target, epsilon)


if __name__ == "__main__":
    sample_numbers = [104, 102, 201, 101]
    sample_target = 308
    sample_epsilon = 0.40
    print(approx_subset_sum(sample_numbers, sample_target, sample_epsilon))


"""
Implementation note for the report
----------------------------------
This file implements the heuristic algorithm exactly in the style of CLRS
Chapter 35.5, APPROX-SUBSET-SUM. The problem is treated as an optimization
problem: among all subset sums that are not larger than the target t, the
algorithm tries to return a value as large as possible.

The algorithm starts with L_0 = [0]. At iteration i, it creates the list
L_{i-1} + x_i, merges it with L_{i-1}, removes duplicate sums, trims close
values using delta = epsilon / (2n), and finally removes values greater than the
target. The trimming step is the only difference from the exact iterative
algorithm. Because every kept value is still an actual subset sum, the returned
answer is always feasible. Because each removed value has a close representative
left in the list, CLRS Theorem 35.8 gives the approximation guarantee
OPT / z <= 1 + epsilon.

The helper merge_trim_and_prune implements the same three CLRS operations in a
streaming way. It still processes the two sorted lists in the same order as
MERGE-LISTS followed by TRIM and target pruning, but it avoids storing a large
temporary merged list. This does not change the algorithmic idea; it only makes
the implementation practical for the larger performance experiments in Section
6.

The helper approximate_sum_lists is included for white-box tests and for the
report: it exposes the intermediate L_i lists, making it easy to show how the
algorithm follows the pseudocode. The public solver is approx_subset_sum, and
solve is only a convenient alias used by experiment scripts.
"""
