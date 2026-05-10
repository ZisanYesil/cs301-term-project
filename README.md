# CS301 — Subset Sum Project

## Project Goal

The goal of this project is to analyze the **Subset Sum Problem** both theoretically and experimentally by comparing:

- an **exact (brute-force)** algorithm,
- and a **heuristic (approximate)** algorithm.

The project includes:
- algorithm design,
- correctness analysis,
- complexity analysis,
- random instance generation,
- experimental benchmarking,
- statistical analysis,
- solution quality evaluation,
- and implementation testing.

---

## Problem Definition

Given:
- a set of positive integers,
- and a target value `T`,

determine whether there exists a subset whose sum equals `T`.

**Example:**

```python
Numbers: [3, 7, 12, 19]
Target:  22
Valid subset: 3 + 19 = 22  ✓
```

---

## Algorithms

### Exact Algorithm — Iterative List Merging (`EXACT-SUBSET-SUM`, CLRS Ch. 35)

We use the iterative exact algorithm from CLRS, which builds the list of all reachable subset sums step by step:

```
L₀ = [0]
for i = 1 to n:
    Lᵢ = MERGE-LISTS(Lᵢ₋₁, Lᵢ₋₁ + xᵢ)   # extend with xᵢ added to each sum
    remove from Lᵢ every element > T        # prune infeasible sums
return max(Lₙ)                              # largest reachable sum ≤ T
```

At each step, `Lᵢ` is a sorted list of all subset sums of `{x₁,...,xᵢ}` that do not exceed `T`. The algorithm solves the **optimization version**: find the largest sum ≤ T (not just yes/no).

**Properties:**
- Worst-case time complexity: `O(2^n)` — list length can double each step
- Always returns the optimal solution (`OPT`)
- Structurally identical to FPTAS — trimming is the only difference
- Used for small/medium inputs and as the ground truth (`OPT`) in quality evaluation

> **Why not backtracking?** Both approaches are exponential. The iterative list method is
> chosen because it shares the exact same structure as the FPTAS — making the
> theoretical comparison between exact and heuristic clean and direct.

---

### Heuristic Algorithm — FPTAS (Trimming-based Approximation, CLRS Ch. 35)

We use the `APPROX-SUBSET-SUM` algorithm from CLRS, which is a **Fully Polynomial-Time Approximation Scheme (FPTAS)** built by adding a trimming step to the exact algorithm.

**How it works:**
1. Start with `L₀ = [0]`, same as the exact algorithm.
2. At each step `i`, merge and extend the list: `Lᵢ = MERGE-LISTS(Lᵢ₋₁, Lᵢ₋₁ + xᵢ)`.
3. **Trim** `Lᵢ` using parameter `δ = ε / 2n`: remove any value `y` if there is already a value `z` in the list with `y / (1 + δ) ≤ z ≤ y`. This keeps only representative values.
4. Remove all elements greater than `T`.
5. Return `z* = max(Lₙ)` — the best approximation found.

**Parameter distinction (important for the report):**

| Symbol | Meaning |
|---|---|
| `ε` | User-facing approximation parameter (e.g., `0.1` = allow up to 10% loss) |
| `δ = ε / 2n` | Per-step trimming parameter applied inside the algorithm |

**Approximation guarantee (Theorem 35.8, CLRS):**

> If `OPT` is the optimal sum (largest subset sum ≤ T), then FPTAS returns `z*` such that:
> `OPT / z* ≤ (1 + ε/2n)^n ≤ e^(ε/2) ≤ 1 + ε`

**Properties:**
- Time complexity: `O(n² / ε)` — polynomial in both `n` and `1/ε`
- Approximation ratio: `z* ≥ (1 − ε) · OPT` — provable bound (CLRS Theorem 35.8)
- Default: `ε = 0.1` (configurable)
- Solves the **optimization version**: maximizes sum ≤ T

> **Why not Greedy?** Greedy descending fails on many valid instances
> (e.g., `S = [10, 7, 6], T = 13` → Greedy misses `7 + 6 = 13`).
> It has no provable approximation ratio for Subset Sum, making theoretical
> analysis impossible. FPTAS avoids both problems.

---

## Quality Evaluation

Both algorithms solve the **optimization version** of Subset Sum: find the largest subset sum ≤ T. This makes comparison straightforward.

We compare heuristic results against the exact optimum using:

```
quality_ratio = heuristic_sum / OPT
```

where `OPT = max(Lₙ)` from the exact algorithm on the same instance.

- `1.0` → Heuristic found the same answer as the exact algorithm
- `0.9` → Heuristic is within 10% of optimal

**Important:** `OPT` is not always equal to `T`. Even with `guaranteed_solution=True`, the generator sets `T` to the sum of a random subset — but the exact algorithm may find a different (larger or equal) subset sum ≤ T. Therefore, always use `OPT` from the exact algorithm, not `T`, as the denominator.

The FPTAS guarantees: `quality_ratio ≥ (1 − ε) = 0.9` for `ε = 0.1` (Theorem 35.8, CLRS).

---

## Main Project Objectives

1. Exact algorithms are correct but scale poorly (`Θ(2^n)`).
2. Heuristic algorithms scale efficiently (`O(n² / ε)`).
3. Heuristics trade optimality for speed, with a provable quality bound.
4. Experimental results support theoretical complexity analysis.
5. Statistical confidence intervals validate experimental measurements.

---

## Team Responsibilities

### Member A — Theory & Report Lead

- Section 1: Problem Description (overview, decision/optimization form, examples, applications)
- Section 1.6: NP-Completeness theorem + proof (via reduction from Partition problem; cite Garey & Johnson 1979)
- Section 3: Correctness proofs for both algorithms
- Section 8: Discussion
- References (`references.bib`)
- Overleaf / LaTeX organization and final formatting

### Member B — Exact Algorithm Engineer

- `brute_force.py` — iterative list merging (`EXACT-SUBSET-SUM`, CLRS Ch. 35)
- `tests.py` — functional testing (see Testing section)
- Section 2.1 & 3.1 in report (pseudocode, correctness, complexity)
- Section 5.1: initial testing report
- Exact algorithm runtime experiments (Section 6)

### Member C — Heuristic & Experimental Analysis Lead

- `heuristic.py` — FPTAS with trimming
- `generator.py` — parametric random instance generator
- `experiments.py` — runtime measurement infrastructure
- `analysis.py` — statistical analysis and plotting
- Sections 2.2, 3.2, 4, 5.2, 6 (heuristic), 7, 8 in report

---

## Repository Structure

```text
project/
│
├── README.md
│
├── report/
│   ├── main.tex
│   └── references.bib
│
├── src/
│   ├── brute_force.py       # Exact: iterative list merging (EXACT-SUBSET-SUM, CLRS Ch.35)
│   ├── heuristic.py         # Heuristic: FPTAS with trimming (ε=0.1 default)
│   ├── generator.py         # Parametric random instance generator
│   ├── experiments.py       # Runtime measurement + CSV export
│   ├── analysis.py          # Confidence intervals, curve fitting, plots
│   └── tests.py             # Functional tests for both algorithms
│
├── data/
│   ├── brute_force_results.csv
│   ├── heuristic_results.csv
│   └── quality_results.csv
│
├── plots/
│   ├── brute_force_runtime.png
│   ├── heuristic_runtime.png
│   ├── heuristic_loglog.png
│   └── quality_ratio.png
│
├── presentation/
│   └── CS301_Project_Group_XXX.pptx
│
└── docs/
    └── notes.md
```

---

## Experimental Plan

### Instance Generator (`generator.py`)

```python
generate(n, max_val=100, seed=None, guaranteed_solution=True)
```

- `guaranteed_solution=True` → pick a random subset, set T = its sum (ensures OPT exists)
- `guaranteed_solution=False` → random T, may have no solution
- Always pass a `seed` for reproducibility

### Exact Algorithm Experiments

| Input sizes | Repetitions | Expected behavior |
|---|---|---|
| n = 5, 10, 15, 20, 25 | 30 per size | Exponential runtime growth |

Stop increasing n when average runtime exceeds ~60 seconds.

### Heuristic Algorithm Experiments

| Input sizes | Repetitions | Expected behavior |
|---|---|---|
| n = 10, 50, 100, 500, 1000, 5000, 10000 | 30 per size | Polynomial runtime growth |

Use `guaranteed_solution=True` for consistent comparison.

### Statistical Requirements

For each `(algorithm, n)` pair:
- Run **30 repetitions**
- Compute mean `a` and half-width `b` of the **90% confidence interval** using t-distribution
- Verify **`b/a < 0.1`** (narrow interval condition required by the project)
- Report the `b/a` value in a table for every input size

```python
# In analysis.py
from scipy import stats

def confidence_interval(times, confidence=0.90):
    n = len(times)
    mean = np.mean(times)
    se = stats.sem(times)
    h = se * stats.t.ppf((1 + confidence) / 2, df=n - 1)
    return mean, h  # a, b  →  check b/a < 0.1
```

### Quality Evaluation Experiments

- Run on n = 5, 8, 10, 12, 15, 18, 20 (exact algorithm must also be feasible)
- Use `guaranteed_solution=True`
- 30 instances per size
- For each instance: run both algorithms, compute `quality_ratio = heuristic_sum / OPT` where `OPT` is the exact algorithm's result
- Plot mean ± std of quality_ratio across input sizes
- Verify FPTAS guarantee: ratio ≥ 0.9 for all instances with ε = 0.1

---

## Functional Testing (`tests.py`)

| Test | Description |
|---|---|
| `test_empty_input` | Numbers = [], T = 0 → max sum = 0 |
| `test_single_match` | Numbers = [5], T = 5 → OPT = 5 |
| `test_single_no_match` | Numbers = [5], T = 3 → OPT = 0 |
| `test_impossible` | All elements > T → OPT = 0 |
| `test_full_set` | T = sum of all elements |
| `test_guaranteed_random` | generator with guaranteed_solution=True |
| `test_brute_vs_heuristic` | Same instance, compare results |
| `test_stress` | 100 random instances, check no crash |
| `test_heuristic_ratio` | Assert quality_ratio ≥ (1-ε) on 50 instances |

Use both **black-box** (input/output only) and **white-box** (check intermediate states) testing methods.

---

## Tools & Technologies

| Category | Tool |
|---|---|
| Language | Python 3.x |
| Libraries | `numpy`, `pandas`, `matplotlib`, `scipy`, `time` |
| Documentation | Overleaf / LaTeX (`algorithm2e` for pseudocode) |
| Version Control | GitHub |
| Notebooks | Jupyter (`.ipynb` for submission) |

---

## Key References

1. Cormen, T. H. et al. (2009). *Introduction to Algorithms* (CLRS), 3rd ed. Chapter 35.5. — **Primary source** for both `EXACT-SUBSET-SUM` and `APPROX-SUBSET-SUM` (FPTAS)
2. Garey, M. R., & Johnson, D. S. (1979). *Computers and Intractability*. — NP-Completeness proof
3. Vazirani, V. V. (2001). *Approximation Algorithms*. Chapter 8. — Additional FPTAS analysis

---

## Submission Format

```
CS301_Project_Report_Group_XXX.zip
├── CS301_Project_Report_Group_XXX.pdf
└── CS301_Project_Report_Group_XXX.ipynb
```

---

## Important Notes

- Keep commits clean and descriptive.
- Push changes regularly; do not modify others' code without communication.
- Use `random.seed()` in all experiments for reproducibility.
- Keep report and code synchronized — every section references the correct file.
- Every member must understand all sections of the project.