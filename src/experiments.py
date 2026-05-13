"""Benchmark scripts for the Subset Sum project."""

from __future__ import annotations

import csv
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from brute_force import exact_subset_sum
from generator import generate


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
BRUTE_FORCE_CSV = DATA_DIR / "brute_force_results.csv"


def run_brute_force_experiments(
    sizes: list[int] | None = None,
    repetitions: int = 30,
    max_val: int = 100,
    output_path: Path = BRUTE_FORCE_CSV,
) -> Path:
    """Measure exact algorithm runtime and save the results as CSV."""
    if sizes is None:
        sizes = [5, 10, 15, 20, 25]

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


if __name__ == "__main__":
    path = run_brute_force_experiments()
    print(f"Saved brute-force results to {path}")
