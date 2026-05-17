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
HEURISTIC_PERFORMANCE_CSV = DATA_DIR / "heuristic_performance_results.csv"
HEURISTIC_SUMMARY_CSV = DATA_DIR / "heuristic_performance_summary.csv"
QUALITY_RESULTS_CSV = DATA_DIR / "quality_results.csv"
QUALITY_SUMMARY_CSV = DATA_DIR / "quality_summary.csv"
HEURISTIC_RUNTIME_PLOT = PLOTS_DIR / "heuristic_runtime.png"
HEURISTIC_LOGLOG_PLOT = PLOTS_DIR / "heuristic_loglog.png"
QUALITY_PLOT = PLOTS_DIR / "quality_ratio.png"

T_CRITICAL_90 = {
    1: 6.3138,
    2: 2.9200,
    3: 2.3534,
    4: 2.1318,
    5: 2.0150,
    6: 1.9432,
    7: 1.8946,
    8: 1.8595,
    9: 1.8331,
    10: 1.8125,
    11: 1.7959,
    12: 1.7823,
    13: 1.7709,
    14: 1.7613,
    15: 1.7531,
    16: 1.7459,
    17: 1.7396,
    18: 1.7341,
    19: 1.7291,
    20: 1.7247,
    21: 1.7207,
    22: 1.7171,
    23: 1.7139,
    24: 1.7109,
    25: 1.7081,
    26: 1.7056,
    27: 1.7033,
    28: 1.7011,
    29: 1.6991,
    30: 1.6973,
}


def _mean(values: list[float]) -> float:
    return sum(values) / len(values)


def _sample_std(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    mean = _mean(values)
    variance = sum((value - mean) ** 2 for value in values) / (len(values) - 1)
    return math.sqrt(variance)


def _t_critical_90(df: int) -> float:
    """Return the two-sided 90% t critical value for the given degrees of freedom."""
    if df <= 0:
        raise ValueError("degrees of freedom must be positive")
    if df in T_CRITICAL_90:
        return T_CRITICAL_90[df]
    return 1.645


def confidence_interval_90(values: list[float]) -> tuple[float, float, float, float]:
    """Return mean, half-width, lower bound, and upper bound for a 90% CI."""
    if len(values) < 2:
        raise ValueError("at least two measurements are required")

    mean = _mean(values)
    std = _sample_std(values)
    standard_error = std / math.sqrt(len(values))
    half_width = _t_critical_90(len(values) - 1) * standard_error
    return mean, half_width, max(mean - half_width, 0.0), mean + half_width


def _linear_fit(xs: list[float], ys: list[float]) -> tuple[float, float]:
    """Return slope and intercept for y = slope * x + intercept."""
    x_mean = _mean(xs)
    y_mean = _mean(ys)
    numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
    denominator = sum((x - x_mean) ** 2 for x in xs)
    if denominator == 0:
        raise ValueError("x values must not all be equal")
    slope = numerator / denominator
    intercept = y_mean - slope * x_mean
    return slope, intercept


def summarize_heuristic_performance(
    input_path: Path = HEURISTIC_PERFORMANCE_CSV,
    output_path: Path = HEURISTIC_SUMMARY_CSV,
) -> Path:
    """Create the Section 6 confidence-interval table for heuristic runtimes."""
    runtimes_by_size: dict[int, list[float]] = defaultdict(list)

    with input_path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            runtimes_by_size[int(row["n"])].append(float(row["runtime_seconds"]))

    rows = []
    for n in sorted(runtimes_by_size):
        values = runtimes_by_size[n]
        mean, half_width, lower, upper = confidence_interval_90(values)
        relative_width = half_width / mean if mean > 0 else 0.0
        rows.append(
            {
                "n": n,
                "repetitions": len(values),
                "mean_runtime_seconds": f"{mean:.10f}",
                "ci_90_half_width": f"{half_width:.10f}",
                "ci_90_lower": f"{lower:.10f}",
                "ci_90_upper": f"{upper:.10f}",
                "b_over_a": f"{relative_width:.6f}",
                "narrow_enough": relative_width < 0.1,
            }
        )

    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "n",
                "repetitions",
                "mean_runtime_seconds",
                "ci_90_half_width",
                "ci_90_lower",
                "ci_90_upper",
                "b_over_a",
                "narrow_enough",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    return output_path


def plot_heuristic_runtime(
    summary_path: Path = HEURISTIC_SUMMARY_CSV,
    output_path: Path = HEURISTIC_RUNTIME_PLOT,
) -> Path:
    """Plot mean heuristic runtime with 90% confidence intervals."""
    rows = []
    with summary_path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows.extend(reader)

    sizes = [int(row["n"]) for row in rows]
    means = [float(row["mean_runtime_seconds"]) for row in rows]
    errors = [float(row["ci_90_half_width"]) for row in rows]

    output_path.parent.mkdir(parents=True, exist_ok=True)

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    ax.errorbar(
        sizes,
        means,
        yerr=errors,
        marker="o",
        linewidth=2,
        capsize=4,
        color="#2a6f97",
        ecolor="#61a5c2",
        label="mean runtime with 90% CI",
    )
    ax.set_xlabel("Input size (n)", fontsize=11)
    ax.set_ylabel("Runtime (seconds)", fontsize=11)
    ax.set_title("Heuristic FPTAS Runtime", fontsize=14, pad=12)
    ax.tick_params(axis="both", labelsize=10)
    if len(sizes) > 6:
        plt.setp(ax.get_xticklabels(), rotation=35, ha="right")
    ax.grid(True, axis="y", alpha=0.28)
    ax.grid(True, axis="x", alpha=0.12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    fig.tight_layout()
    fig.savefig(output_path, dpi=220)
    plt.close(fig)

    return output_path


def plot_heuristic_loglog_fit(
    summary_path: Path = HEURISTIC_SUMMARY_CSV,
    output_path: Path = HEURISTIC_LOGLOG_PLOT,
) -> tuple[Path, float, float, float]:
    """Create a log-log plot and return the fitted power-law parameters.

    The fit is log(runtime) = alpha * log(n) + beta, which corresponds to
    runtime = exp(beta) * n^alpha.

    Rows with ``n <= 0`` are omitted from the fit and from the log-log series
    because log(n) is undefined at zero.
    """
    rows = []
    with summary_path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows.extend(reader)

    sizes_all = [int(row["n"]) for row in rows]
    means_all = [float(row["mean_runtime_seconds"]) for row in rows]

    paired = [
        (n, max(m, 1e-18))
        for n, m in zip(sizes_all, means_all)
        if n > 0 and m >= 0
    ]
    if len(paired) < 2:
        raise ValueError("need at least two sizes with n > 0 for log-log fit")

    sizes = [p[0] for p in paired]
    means = [p[1] for p in paired]
    log_sizes = [math.log(n) for n in sizes]
    log_means = [math.log(value) for value in means]
    alpha, beta = _linear_fit(log_sizes, log_means)
    coefficient = math.exp(beta)
    fitted = [coefficient * (n**alpha) for n in sizes]

    output_path.parent.mkdir(parents=True, exist_ok=True)

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    ax.loglog(
        sizes,
        means,
        marker="o",
        linewidth=0,
        color="#2a6f97",
        label="measured mean runtime",
    )
    ax.loglog(
        sizes,
        fitted,
        linewidth=2,
        color="#b23a48",
        label=f"fit: {coefficient:.3e} * n^{alpha:.3f}",
    )
    ax.set_xlabel("Input size (n), log scale", fontsize=11)
    ax.set_ylabel("Runtime (seconds), log scale", fontsize=11)
    ax.set_title("Heuristic FPTAS Log-Log Runtime Fit", fontsize=14, pad=12)
    ax.tick_params(axis="both", labelsize=10)
    ax.grid(True, which="both", alpha=0.22)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    fig.tight_layout()
    fig.savefig(output_path, dpi=220)
    plt.close(fig)

    return output_path, alpha, beta, coefficient


def summarize_quality_results(
    input_path: Path = QUALITY_RESULTS_CSV,
    output_path: Path = QUALITY_SUMMARY_CSV,
) -> Path:
    """Summarize heuristic quality ratios by input size for Section 7."""
    ratios_by_size: dict[int, list[float]] = defaultdict(list)
    pass_counts: dict[int, int] = defaultdict(int)

    with input_path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            n = int(row["n"])
            ratios_by_size[n].append(float(row["quality_ratio"]))
            if row["guarantee_passed"] == "True":
                pass_counts[n] += 1

    rows = []
    for n in sorted(ratios_by_size):
        ratios = ratios_by_size[n]
        rows.append(
            {
                "n": n,
                "instances": len(ratios),
                "mean_quality_ratio": f"{_mean(ratios):.6f}",
                "std_quality_ratio": f"{_sample_std(ratios):.6f}",
                "min_quality_ratio": f"{min(ratios):.6f}",
                "max_quality_ratio": f"{max(ratios):.6f}",
                "guarantee_pass_count": pass_counts[n],
                "all_guarantees_passed": pass_counts[n] == len(ratios),
            }
        )

    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "n",
                "instances",
                "mean_quality_ratio",
                "std_quality_ratio",
                "min_quality_ratio",
                "max_quality_ratio",
                "guarantee_pass_count",
                "all_guarantees_passed",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    return output_path


def plot_quality_ratio(
    summary_path: Path = QUALITY_SUMMARY_CSV,
    output_path: Path = QUALITY_PLOT,
) -> Path:
    """Plot mean quality ratio with standard deviation by input size."""
    rows = []
    with summary_path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows.extend(reader)

    sizes = [int(row["n"]) for row in rows]
    means = [float(row["mean_quality_ratio"]) for row in rows]
    stds = [float(row["std_quality_ratio"]) for row in rows]

    output_path.parent.mkdir(parents=True, exist_ok=True)

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    ax.errorbar(
        sizes,
        means,
        yerr=stds,
        marker="o",
        linewidth=2,
        capsize=4,
        color="#386641",
        ecolor="#a7c957",
        label="mean quality ratio +/- std. dev.",
    )
    ax.axhline(
        y=0.9,
        color="#bc4749",
        linestyle="--",
        linewidth=1.6,
        label="1 - epsilon threshold",
    )
    ax.set_xlabel("Input size (n)", fontsize=11)
    ax.set_ylabel("Quality ratio: heuristic / OPT", fontsize=11)
    ax.set_title("Heuristic Solution Quality", fontsize=14, pad=12)
    ax.set_ylim(0.88, 1.01)
    ax.set_xticks(sizes)
    ax.tick_params(axis="both", labelsize=10)
    ax.grid(True, axis="y", alpha=0.28)
    ax.grid(True, axis="x", alpha=0.12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=9, loc="lower left")
    fig.tight_layout()
    fig.savefig(output_path, dpi=220)
    plt.close(fig)

    return output_path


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
    fig, ax = plt.subplots(figsize=(10.0, 5.2))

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
    ax.tick_params(axis="both", labelsize=9)
    if len(sizes) > 8:
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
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
    brute_force_path = plot_brute_force_runtime()
    summary_path = summarize_heuristic_performance()
    runtime_path = plot_heuristic_runtime()
    loglog_path, alpha, beta, coefficient = plot_heuristic_loglog_fit()
    quality_summary_path = summarize_quality_results()
    quality_plot_path = plot_quality_ratio()
    print(f"Saved brute-force runtime plot to {brute_force_path}")
    print(f"Saved heuristic summary to {summary_path}")
    print(f"Saved heuristic runtime plot to {runtime_path}")
    print(f"Saved heuristic log-log plot to {loglog_path}")
    print(f"Fitted runtime: T(n) = {coefficient:.6e} * n^{alpha:.6f}")
    print(f"Saved quality summary to {quality_summary_path}")
    print(f"Saved quality plot to {quality_plot_path}")


"""
Implementation note for Section 6
---------------------------------
This file uses the statistical method required by the project template. For
each input size, the runtime measurements are summarized by a 90% confidence
interval [a - b, a + b], where a is the sample mean and b is the t-distribution
half-width. The table also reports b / a, and the interval is marked narrow
enough only when b / a < 0.1.

The log-log fitting function models the observed practical running time as
T(n) = c * n^alpha. This is not a replacement for the theoretical complexity
analysis; it is an empirical model derived from the measured mean runtimes.
"""


"""
Implementation note for Section 7
---------------------------------
The quality analysis groups the ratios heuristic_value / OPT by input size. The
exact algorithm provides OPT, so these experiments must remain small enough for
the exact algorithm to finish reliably. The plot shows the mean quality ratio
with one sample standard deviation, and it marks the 1 - epsilon threshold used
to check the FPTAS guarantee in the experiments.
"""
