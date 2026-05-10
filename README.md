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

# Problem Definition

Given:
- a set of positive integers,
- and a target value `T`,

determine whether there exists a subset whose sum equals `T`.

Example:

Numbers:
```python
[3, 7, 12, 19]
```

Target:
```python
22
```

Valid subset:
```python
3 + 19 = 22
```

---

# Algorithms

## Exact Algorithm
We will use:
- Recursive Exhaustive Search / Backtracking

Purpose:
- guarantees the optimal/correct solution,
- explores all possible subsets,
- exponential time complexity.

---

## Heuristic Algorithm
We will use:
- Greedy Descending Heuristic

Approach:
- sort numbers in descending order,
- greedily pick numbers without exceeding the target.

Purpose:
- fast approximation,
- scalable for large inputs,
- does not guarantee optimality.

---

# Main Project Objectives

We aim to demonstrate:

1. Exact algorithms are correct but scale poorly.
2. Heuristic algorithms scale efficiently.
3. Heuristics trade optimality for speed.
4. Experimental results support theoretical complexity analysis.

---

# Team Responsibilities

---

## Member A — Theory & Report Lead

Responsible for:
- Problem Description
- NP-Completeness / Hardness section
- Correctness proofs
- Discussion section
- References
- Overleaf/Latex organization
- Final report formatting

---

## Member B — Exact Algorithm Engineer

Responsible for:
- brute-force implementation
- recursive search logic
- exact solution generation
- complexity analysis
- exact runtime experiments
- functional testing

---

## Member C — Heuristic & Experimental Analysis Lead

Responsible for:
- heuristic implementation
- random instance generator
- CSV experiment infrastructure
- runtime measurements
- statistical analysis
- confidence intervals
- plotting and visualization

---

# Repository Structure

```text
project/
│
├── README.md
│
├── report/
│   ├── main.tex
│   ├── references.bib
│
├── src/
│   ├── brute_force.py
│   ├── heuristic.py
│   ├── generator.py
│   ├── experiments.py
│   ├── analysis.py
│   ├── tests.py
│
├── data/
│   ├── experiment_results.csv
│
├── plots/
│   ├── runtime_plot.png
│   ├── quality_plot.png
│   ├── log_plot.png
│
├── presentation/
│
└── docs/
```

---

# Experimental Plan

We will compare:
- runtime,
- scalability,
- memory behavior,
- and solution quality.

---

## Exact Algorithm Experiments

Small/medium input sizes:
- due to exponential complexity.

Expected behavior:
- runtime explosion as input size increases.

---

## Heuristic Algorithm Experiments

Large input sizes:
- significantly more scalable.

Expected behavior:
- near-linear or polynomial runtime growth.

---

# Statistical Analysis

For each input size:
- multiple runs will be executed,
- average runtime will be computed,
- confidence intervals will be calculated,
- approximation quality will be measured.

---

# Quality Evaluation

We will compare heuristic results against optimal solutions using:

```math
quality ratio = heuristic solution / optimal solution
```

This helps evaluate how close the heuristic gets to the exact answer.

---

# Functional Testing

We will test:
- edge cases,
- impossible cases,
- empty inputs,
- random instances,
- stress cases.

Goal:
- verify implementation correctness.

---

# Tools & Technologies

Language:
- Python

Libraries:
- numpy
- pandas
- matplotlib
- scipy
- statistics
- time

Documentation:
- Overleaf / Latex

Version Control:
- GitHub

---

# Important Notes

- Keep commits clean and descriptive.
- Push changes regularly.
- Do not directly modify others' code without communication.
- Keep report and code synchronized.
- Every member should understand all sections of the project.

---