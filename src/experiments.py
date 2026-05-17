"""Benchmark scripts for the Subset Sum project."""

from __future__ import annotations

import csv
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from brute_force import exact_subset_sum
from generator import generate
from heuristic import approx_subset_sum, quality_ratio


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
BRUTE_FORCE_CSV = DATA_DIR / "brute_force_results.csv"
HEURISTIC_INITIAL_CSV = DATA_DIR / "heuristic_initial_tests.csv"
HEURISTIC_PERFORMANCE_CSV = DATA_DIR / "heuristic_performance_results.csv"
QUALITY_RESULTS_CSV = DATA_DIR / "quality_results.csv"


def run_brute_force_experiments(
    sizes: list[int] | None = None,
    repetitions: int = 30,
    max_val: int = 100,
    output_path: Path = BRUTE_FORCE_CSV,
) -> Path:
    """Measure exact algorithm runtime and save the results as CSV."""
    if sizes is None:
        sizes = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 100, 200, 300]

    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    for n in sizes:
        for run in range(repetitions):
            seed = 301_000 + n * 100 + run
            numbers, target = generate(
                n=n,
                max_val=max_val,
                seed=seed,
                guaranteed_solution=True,
            )

            start = time.perf_counter()
            optimum = exact_subset_sum(numbers, target)
            runtime = time.perf_counter() - start

            rows.append(
                {
                    "algorithm": "brute_force",
                    "n": n,
                    "run": run + 1,
                    "seed": seed,
                    "target": target,
                    "input_sum": sum(numbers),
                    "optimum": optimum,
                    "runtime_seconds": f"{runtime:.10f}",
                }
            )

    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "algorithm",
                "n",
                "run",
                "seed",
                "target",
                "input_sum",
                "optimum",
                "runtime_seconds",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    return output_path


def run_heuristic_initial_tests(
    sample_count: int = 20,
    epsilon: float = 0.1,
    max_val: int = 100,
    output_path: Path = HEURISTIC_INITIAL_CSV,
) -> Path:
    """Run the initial implementation test for the CLRS FPTAS heuristic.

    The report template asks for 15-20 generated samples. We use 20 samples from
    the Section 4 random generator. The exact solver is also run on these small
    and medium instances so that the heuristic result can be checked against the
    optimum during the initial test.
    """
    if sample_count < 1:
        raise ValueError("sample_count must be positive")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    sizes = [5, 8, 10, 12, 15, 18, 20, 22, 24, 25]

    for run in range(sample_count):
        n = sizes[run % len(sizes)]
        seed = 502_000 + run
        numbers, target = generate(
            n=n,
            max_val=max_val,
            seed=seed,
            guaranteed_solution=True,
        )

        exact_start = time.perf_counter()
        optimum = exact_subset_sum(numbers, target)
        exact_runtime = time.perf_counter() - exact_start

        heuristic_start = time.perf_counter()
        heuristic_value = approx_subset_sum(numbers, target, epsilon=epsilon)
        heuristic_runtime = time.perf_counter() - heuristic_start

        ratio = quality_ratio(heuristic_value, optimum)
        passed = heuristic_value <= target and ratio >= 1 - epsilon

        rows.append(
            {
                "test_id": run + 1,
                "n": n,
                "seed": seed,
                "epsilon": epsilon,
                "target": target,
                "input_sum": sum(numbers),
                "optimum": optimum,
                "heuristic_value": heuristic_value,
                "quality_ratio": f"{ratio:.6f}",
                "exact_runtime_seconds": f"{exact_runtime:.10f}",
                "heuristic_runtime_seconds": f"{heuristic_runtime:.10f}",
                "passed": passed,
            }
        )

    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "test_id",
                "n",
                "seed",
                "epsilon",
                "target",
                "input_sum",
                "optimum",
                "heuristic_value",
                "quality_ratio",
                "exact_runtime_seconds",
                "heuristic_runtime_seconds",
                "passed",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    return output_path


def run_heuristic_performance_experiments(
    sizes: list[int] | None = None,
    repetitions: int = 30,
    epsilon: float = 0.1,
    max_val: int = 100,
    output_path: Path = HEURISTIC_PERFORMANCE_CSV,
) -> Path:
    """Measure heuristic runtime for Section 6 performance testing.

    Each input size is measured repeatedly so that analysis.py can compute the
    90% confidence interval [a - b, a + b] and the narrowness value b / a.
    """
    if sizes is None:
        sizes = [25, 50, 100, 250, 500, 1000]
    if repetitions < 2:
        raise ValueError("repetitions must be at least 2 for confidence intervals")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    for n in sizes:
        for run in range(repetitions):
            seed = 606_000 + n * 100 + run
            numbers, target = generate(
                n=n,
                max_val=max_val,
                seed=seed,
                guaranteed_solution=True,
            )

            start = time.perf_counter()
            heuristic_value = approx_subset_sum(numbers, target, epsilon=epsilon)
            runtime = time.perf_counter() - start

            rows.append(
                {
                    "algorithm": "heuristic_fptas",
                    "n": n,
                    "run": run + 1,
                    "seed": seed,
                    "epsilon": epsilon,
                    "target": target,
                    "input_sum": sum(numbers),
                    "heuristic_value": heuristic_value,
                    "runtime_seconds": f"{runtime:.10f}",
                }
            )

    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "algorithm",
                "n",
                "run",
                "seed",
                "epsilon",
                "target",
                "input_sum",
                "heuristic_value",
                "runtime_seconds",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    return output_path


def run_quality_experiments(
    sizes: list[int] | None = None,
    repetitions: int = 30,
    epsilon: float = 0.1,
    max_val: int = 100,
    output_path: Path = QUALITY_RESULTS_CSV,
) -> Path:
    """Compare heuristic quality against the exact optimum for Section 7.

    The exact algorithm is required here because quality is measured as
    heuristic_value / OPT. Therefore, the input sizes are intentionally kept in
    the range where the exact solver can still be used as a reliable oracle.
    """
    if sizes is None:
        sizes = [5, 8, 10, 12, 15, 18, 20]
    if repetitions < 1:
        raise ValueError("repetitions must be positive")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    for n in sizes:
        for run in range(repetitions):
            seed = 707_000 + n * 100 + run
            numbers, target = generate(
                n=n,
                max_val=max_val,
                seed=seed,
                guaranteed_solution=True,
            )

            optimum = exact_subset_sum(numbers, target)
            heuristic_value = approx_subset_sum(numbers, target, epsilon=epsilon)
            ratio = quality_ratio(heuristic_value, optimum)
            guarantee_passed = heuristic_value <= target and ratio >= 1 - epsilon

            rows.append(
                {
                    "n": n,
                    "run": run + 1,
                    "seed": seed,
                    "epsilon": epsilon,
                    "target": target,
                    "optimum": optimum,
                    "heuristic_value": heuristic_value,
                    "quality_ratio": f"{ratio:.6f}",
                    "guarantee_threshold": f"{1 - epsilon:.6f}",
                    "guarantee_passed": guarantee_passed,
                }
            )

    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "n",
                "run",
                "seed",
                "epsilon",
                "target",
                "optimum",
                "heuristic_value",
                "quality_ratio",
                "guarantee_threshold",
                "guarantee_passed",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    return output_path


if __name__ == "__main__":
    brute_force_path = run_brute_force_experiments()
    heuristic_path = run_heuristic_initial_tests()
    performance_path = run_heuristic_performance_experiments()
    quality_path = run_quality_experiments()
    print(f"Saved brute-force results to {brute_force_path}")
    print(f"Saved heuristic initial tests to {heuristic_path}")
    print(f"Saved heuristic performance results to {performance_path}")
    print(f"Saved quality results to {quality_path}")


"""
Implementation note for Section 5.2
-----------------------------------
The function run_heuristic_initial_tests performs the first implementation test
for the heuristic algorithm. It uses the project generator to create 20 Subset
Sum instances, which satisfies the report requirement of testing with 15-20
samples. For each sample, it runs the CLRS APPROX-SUBSET-SUM implementation with
epsilon = 0.1. The exact algorithm is also executed because these initial inputs
are intentionally small enough to make exact comparison feasible.

The CSV output records the target, exact optimum, heuristic result, quality
ratio, runtimes, and a pass/fail flag. A sample passes when the heuristic value
does not exceed the target and when heuristic_value / OPT is at least
1 - epsilon. This matches the approximation guarantee used in the report.
"""


"""
Implementation note for Section 6
---------------------------------
The function run_heuristic_performance_experiments creates the raw runtime data
used in the performance analysis. It measures only the heuristic algorithm,
because Section 6 focuses on the practical running time of the approximation
algorithm from Section 2.2. For every input size, it runs 30 independently
generated instances with fixed seeds for reproducibility. These repeated
measurements are required for the 90% confidence intervals used in the report.
"""


"""
Implementation note for Section 7
---------------------------------
The function run_quality_experiments measures how close the heuristic result is
to the exact optimum in practice. For each generated instance, it first runs the
exact iterative Subset Sum algorithm to obtain OPT. Then it runs the CLRS FPTAS
heuristic and records the ratio heuristic_value / OPT. With epsilon = 0.1, the
expected theoretical threshold is 1 - epsilon = 0.9. The experiment also records
whether each instance satisfies this threshold.
"""
