"""One-sided paired sign-flip tests for the version A and B results."""

import csv
import random
from pathlib import Path
from statistics import fmean, stdev

RESULTS = Path(__file__).resolve().parent / "results"
DRAWS = 10_000
SEED = 0
ALPHA = 0.05


def load(version):
    rows = {}
    with (RESULTS / f"{version}.csv").open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            key = row["text"], row["noise"], float(row["level"])
            if key in rows:
                raise ValueError(f"Duplicate key in {version}: {key}")
            rows[key] = row
    return rows


def test_metric(pairs, metric):
    a = [float(left[metric]) for left, _ in pairs]
    b = [float(right[metric]) for _, right in pairs]
    differences = [y - x for x, y in zip(a, b)]
    observed = fmean(differences)
    sd = stdev(differences)
    effect = f"{observed / sd:.4f}" if sd else "undefined"

    # Reuse the same random sign patterns for both metrics and count ties.
    rng = random.Random(SEED)
    extreme = 0
    for _ in range(DRAWS):
        permuted = fmean(d if rng.getrandbits(1) else -d for d in differences)
        extreme += permuted >= observed
    p = (extreme + 1) / (DRAWS + 1)
    return fmean(a), fmean(b), observed, p, effect


def main():
    a, b = load("A"), load("B")
    if a.keys() != b.keys():
        raise ValueError(f"Unpaired keys: {a.keys() ^ b.keys()}")
    pairs = [(a[k], b[k]) for k in sorted(a)]
    if len(pairs) < 2:
        raise ValueError("At least two pairs are required")
    lines = [
        "# Version B versus version A",
        "",
        "**H0** — B is no better than A for each metric (population mean B − A ≤ 0).",
        "",
        f"{len(pairs)} pairs matched by text, noise and level · {DRAWS:,} random sign flips "
        f"per metric · seed {SEED} · one-sided alternative B > A · α = {ALPHA}",
        "",
        "Effect size = mean(B − A) / sample SD(B − A). "
        "Monte Carlo p = (draws at least as large as observed + 1) / (total draws + 1).",
        "",
        "| Metric | Mean A | Mean B | Mean B − A | One-sided p | Effect size |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    significant = []
    for metric in ("judge_score", "cosine_sim"):
        ma, mb, diff, p, effect = test_metric(pairs, metric)
        lines.append(f"| {metric} | {ma:.5f} | {mb:.5f} | {diff:.5f} | {p:.4f} | {effect} |")
        if p < ALPHA:
            significant.append(metric)
    if significant:
        conclusion = "B showed a statistically significant improvement over A on " + " and ".join(significant) + "."
    else:
        conclusion = "Neither metric showed a statistically significant improvement for B over A."
    lines.extend(["", conclusion])
    (RESULTS / "ab.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
