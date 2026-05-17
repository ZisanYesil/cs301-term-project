"""Exact solution for the optimization version of Subset Sum."""

from __future__ import annotations


def _validate_input(numbers: list[int] | tuple[int, ...], target: int) -> None:
    """Check that the instance matches the project assumptions."""
    if target < 0:
        raise ValueError("target must be non-negative")
    if any(number <= 0 for number in numbers):
        raise ValueError("all numbers must be positive integers")


def merge_lists(left: list[int], right: list[int]) -> list[int]:
    """Merge two sorted lists into one sorted list without duplicates."""
    merged: list[int] = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        if left[i] < right[j]:
            value = left[i]
            i += 1
        elif right[j] < left[i]:
            value = right[j]
            j += 1
        else:
            value = left[i]
            i += 1
            j += 1

        if not merged or merged[-1] != value:
            merged.append(value)

    while i < len(left):
        value = left[i]
        if not merged or merged[-1] != value:
            merged.append(value)
        i += 1

    while j < len(right):
        value = right[j]
        if not merged or merged[-1] != value:
            merged.append(value)
        j += 1

    return merged


def reachable_sum_lists(numbers: list[int] | tuple[int, ...], target: int) -> list[list[int]]:
    """Build the reachable-sum lists L_0, L_1, ..., L_n.

    Running time scales with the lengths of these lists (merge + prune by
    ``target``), not with ``n`` alone; many duplicate sums shrink |L_i|.
    """
    _validate_input(numbers, target)

    lists = [[0]]
    current = [0]

    for number in numbers:
        extended = [value + number for value in current]
        merged = merge_lists(current, extended)
        current = [value for value in merged if value <= target]
        lists.append(current)

    return lists


def exact_subset_sum(numbers: list[int] | tuple[int, ...], target: int) -> int:
    """Return the largest subset sum that does not exceed target."""
    return reachable_sum_lists(numbers, target)[-1][-1]


def has_exact_subset(numbers: list[int] | tuple[int, ...], target: int) -> bool:
    """Check whether the target can be reached exactly."""
    return exact_subset_sum(numbers, target) == target


def solve(numbers: list[int] | tuple[int, ...], target: int) -> int:
    """Alias for the exact solver."""
    return exact_subset_sum(numbers, target)


if __name__ == "__main__":
    sample_numbers = [3, 7, 12, 19]
    sample_target = 22
    print(exact_subset_sum(sample_numbers, sample_target))
