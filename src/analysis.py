"""Analysis helpers for experiment outputs."""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
PLOTS_DIR = PROJECT_ROOT / "plots"
BRUTE_FORCE_CSV = DATA_DIR / "brute_force_results.csv"
BRUTE_FORCE_PLOT = PLOTS_DIR / "brute_force_runtime.png"


def _mean(values: list[float]) -> float:
    return sum(values) / len(values)


def _sample_std(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    mean = _mean(values)
    variance = sum((value - mean) ** 2 for value in values) / (len(values) - 1)
    return math.sqrt(variance)


def plot_brute_force_runtime(
    input_path: Path = BRUTE_FORCE_CSV,
    output_path: Path = BRUTE_FORCE_PLOT,
) -> Path:
    """Create the brute-force runtime plot from the CSV file."""
    runtimes_by_size: dict[int, list[float]] = defaultdict(list)

    with input_path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            runtimes_by_size[int(row["n"])].append(float(row["runtime_seconds"]))

    sizes = sorted(runtimes_by_size)
    means = [_mean(runtimes_by_size[n]) for n in sizes]
    stds = [_sample_std(runtimes_by_size[n]) for n in sizes]
    lower = [max(mean - std, 0.0) for mean, std in zip(means, stds)]
    upper = [mean + std for mean, std in zip(means, stds)]

    output_path.parent.mkdir(parents=True, exist_ok=True)

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, ax = plt.subplots(figsize=(8.5, 5.2))

    ax.fill_between(
        sizes,
        lower,
        upper,
        color="#9ecae1",
        alpha=0.35,
        linewidth=0,
        label="mean +/- std. dev.",
    )
    ax.plot(
        sizes,
        means,
        marker="o",
        markersize=6,
        linewidth=2,
        color="#1f77b4",
        label="mean runtime",
    )
    ax.set_xlabel("Input size (n)", fontsize=11)
    ax.set_ylabel("Runtime (seconds)", fontsize=11)
    ax.set_title("Exact Subset Sum Runtime", fontsize=14, pad=12)
    ax.set_xticks(sizes)
    ax.tick_params(axis="both", labelsize=10)
    ax.grid(True, axis="y", alpha=0.28)
    ax.grid(True, axis="x", alpha=0.12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.text(
        0.99,
        0.03,
        "30 runs per input size",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=9,
        color="#555555",
    )

    fig.tight_layout()
    fig.savefig(output_path, dpi=220)
    plt.close(fig)

    return output_path


if __name__ == "__main__":
    path = plot_brute_force_runtime()
    print(f"Saved brute-force runtime plot to {path}")
