# /// script
# dependencies = ["matplotlib"]
# ///
"""Run with uv run plot.py to chart the existing version A results."""

import csv
from pathlib import Path
from statistics import fmean

from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

RESULTS = Path(__file__).resolve().parent / "results"
LEVELS = (0, 0.2, 0.4)
SERIES = [
    ("cosine_sim", "Cosine similarity", 1, "#1768AC", "o", "-"),
    ("levenshtein_sim", "Levenshtein similarity", 1, "#00796B", "s", "--"),
    ("judge_score", "Judge score / 5", 5, "#C34A13", "D", "-."),
]


def main():
    with (RESULTS / "A.csv").open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    texts = {row["text"] for row in rows}
    fig = Figure(figsize=(11, 5.6), facecolor="white")
    axes = fig.subplots(1, 2, sharey=True)
    fig.subplots_adjust(left=.085, right=.97, bottom=.16, top=.73, wspace=.13)
    fig.suptitle("How noise affects round-trip translation", y=.965,
                 fontsize=19, weight="bold", color="#172E46")
    fig.text(.5, .87, f"Version A  ·  Mean across {len(texts)} texts  ·  Shared clean baseline at 0%",
             ha="center", color="#42566C", fontsize=11)

    for ax, kind, title in zip(axes, ("char", "word"), ("Character noise", "Word noise")):
        groups = []
        for level in LEVELS:
            noise = kind if level else "none"
            group = [r for r in rows if r["noise"] == noise and float(r["level"]) == level]
            if not group or sorted(r["text"] for r in group) != sorted(texts):
                raise ValueError(f"Expected one row per text for {noise} at {level:.0%}")
            groups.append(group)
        for field, label, scale, color, marker, style in SERIES:
            means = [fmean(float(r[field]) / scale for r in group) for group in groups]
            print(kind, field, [round(value, 4) for value in means])
            ax.plot(LEVELS, means, label=label, color=color, marker=marker,
                    linestyle=style, linewidth=2.4, markersize=7, clip_on=False)
        ax.set_title(title, fontsize=13, weight="bold", color="#172E46", pad=12)
        ax.set(xlim=(0, .4), ylim=(0, 1), xlabel="Noise level")
        ax.set_xticks(LEVELS)
        ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#DCE4EC")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=8, colors="#42566C")
    axes[0].set_ylabel("Mean score", labelpad=10)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center",
               bbox_to_anchor=(.5, .859), ncol=3, frameon=False, handlelength=3)
    fig.savefig(RESULTS / "noise-A.png", dpi=180)


if __name__ == "__main__":
    main()
