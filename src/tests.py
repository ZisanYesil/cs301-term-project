"""Tests for the exact solver and random instance generator."""

from __future__ import annotations

import itertools
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from brute_force import exact_subset_sum, has_exact_subset, merge_lists, reachable_sum_lists
from generator import generate, generate_instance


def exhaustive_optimum(numbers: list[int], target: int) -> int:
    """Find the optimum by checking every subset."""
    best = 0
    for size in range(len(numbers) + 1):
        for subset in itertools.combinations(numbers, size):
            total = sum(subset)
            if best < total <= target:
                best = total
    return best


class TestExactSubsetSum(unittest.TestCase):
    def test_empty_input(self) -> None:
        self.assertEqual(exact_subset_sum([], 0), 0)

    def test_single_match(self) -> None:
        self.assertEqual(exact_subset_sum([5], 5), 5)
        self.assertTrue(has_exact_subset([5], 5))

    def test_single_no_match(self) -> None:
        self.assertEqual(exact_subset_sum([5], 3), 0)
        self.assertFalse(has_exact_subset([5], 3))

    def test_impossible(self) -> None:
        self.assertEqual(exact_subset_sum([8, 9, 10], 7), 0)

    def test_full_set(self) -> None:
        numbers = [2, 4, 6, 8]
        self.assertEqual(exact_subset_sum(numbers, sum(numbers)), sum(numbers))

    def test_best_sum_can_be_less_than_target(self) -> None:
        self.assertEqual(exact_subset_sum([8, 5, 3], 10), 8)

    def test_readme_example(self) -> None:
        self.assertEqual(exact_subset_sum([3, 7, 12, 19], 22), 22)

    def test_merge_lists_removes_duplicates(self) -> None:
        self.assertEqual(merge_lists([0, 3, 7], [3, 7, 10]), [0, 3, 7, 10])

    def test_white_box_reachable_lists(self) -> None:
        lists = reachable_sum_lists([3, 7, 12], 15)
        self.assertEqual(lists[0], [0])
        self.assertEqual(lists[1], [0, 3])
        self.assertEqual(lists[2], [0, 3, 7, 10])
        self.assertEqual(lists[3], [0, 3, 7, 10, 12, 15])

    def test_reachable_lists_are_sorted_unique_and_pruned(self) -> None:
        target = 20
        for current in reachable_sum_lists([4, 9, 11, 13], target):
            self.assertEqual(current, sorted(set(current)))
            self.assertTrue(all(value <= target for value in current))

    def test_against_independent_oracle(self) -> None:
        cases = [
            ([10, 7, 6], 13),
            ([4, 11, 13, 24], 30),
            ([1, 2, 5, 9, 20], 17),
            ([15, 5, 5, 5], 10),
        ]
        for numbers, target in cases:
            with self.subTest(numbers=numbers, target=target):
                self.assertEqual(exact_subset_sum(numbers, target), exhaustive_optimum(numbers, target))


class TestGenerator(unittest.TestCase):
    def test_guaranteed_random(self) -> None:
        instance = generate_instance(10, max_val=50, seed=301, guaranteed_solution=True)
        self.assertGreaterEqual(len(instance.numbers), 1)
        self.assertEqual(sum(instance.guaranteed_subset), instance.target)
        self.assertTrue(all(number in instance.numbers for number in instance.guaranteed_subset))

    def test_generator_is_reproducible(self) -> None:
        self.assertEqual(generate(8, max_val=25, seed=42), generate(8, max_val=25, seed=42))

    def test_generator_changes_with_seed(self) -> None:
        self.assertNotEqual(generate(8, max_val=25, seed=1), generate(8, max_val=25, seed=2))

    def test_zero_size_instance(self) -> None:
        self.assertEqual(generate(0, seed=301), ([], 0))

    def test_stress(self) -> None:
        for seed in range(100):
            numbers, target = generate(12, max_val=40, seed=seed, guaranteed_solution=True)
            result = exact_subset_sum(numbers, target)
            self.assertLessEqual(result, target)
            self.assertEqual(result, exhaustive_optimum(numbers, target))


if __name__ == "__main__":
    unittest.main()
