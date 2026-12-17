# /// script
# dependencies = ["matplotlib"]
# ///
"""Compare two meaning-preservation predictions with the human labels."""

import csv
import json
from collections import defaultdict
from pathlib import Path

from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def read_csv(name):
    with (RESULTS / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def label(value):
    return {"yes": True, "true": True, "1": True,
            "no": False, "false": False, "0": False}[value.strip().lower()]


def pair(original, final):
    return tuple(s.replace("\r\n", "\n").strip() for s in (original, final))


def key(row):
    return row["text"], row["noise"], float(row["level"])


def index_predictions(humans, predictions):
    if "id" in predictions[0]:
        by_id = {r["id"]: r for r in predictions}
        if len(by_id) != len(predictions):
            raise ValueError("Duplicate prediction IDs")
        return by_id

    # A.csv has no IDs. Attach human IDs in memory using completed log entries.
    cases = {key(r): r for r in predictions}
    if len(cases) != len(predictions):
        raise ValueError("Duplicate experiment conditions")
    runs = defaultdict(dict)
    with (ROOT / "runs/log-A.jsonl").open(encoding="utf-8-sig") as f:
        for event in map(json.loads, f):
            runs[event["run_id"], key(event)][event["stage"]] = event
    matches = defaultdict(set)
    for (_, case), stages in runs.items():
        if case not in cases or "output" not in stages.get("judge", {}):
            continue
        row = cases[case]
        if float(row["cosine_sim"]) != stages["metrics"]["cosine_sim"]:
            continue
        texts = pair(stages["input"]["original"], stages["translator-en"]["output"])
        matches[texts].add(case)
    by_id = {}
    used = set()
    for h in humans:
        candidates = matches[pair(h["original"], h["final"])]
        if len(candidates) != 1 or candidates & used:
            raise ValueError(f"Missing or ambiguous match for ID {h['id']}")
        used.update(candidates)
        by_id[h["id"]] = cases[next(iter(candidates))]
    return by_id


def evaluate(rows, predict):
    tp = fp = fn = tn = 0
    for actual, row in rows:
        if predict(row):
            if actual:
                tp += 1
            else:
                fp += 1
        elif actual:
            fn += 1
        else:
            tn += 1
    accuracy = (tp + tn) / len(rows)
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    return tp, fp, fn, tn, accuracy, precision, recall


def pct(value):
    return "N/A" if value is None else f"{value:.1%}"


def plot(stats, n):
    fig = Figure(figsize=(10, 5.4))
    fig.subplots_adjust(left=.12, right=.97, bottom=.23, top=.73, wspace=.38)
    fig.suptitle("Agreement with human labels", fontsize=19, weight="bold", y=.96)
    fig.text(.5, .85, f"Version A   ·   {n} labeled pairs   ·   Positive = meaning kept",
             ha="center", color="#44566B", fontsize=11)
    for ax, (name, values) in zip(fig.subplots(1, 2), stats.items()):
        tp, fp, fn, tn, acc, prec, rec = values
        ax.set_title(name, fontsize=13, weight="bold", pad=12)
        ax.set(xlim=(0, 2), ylim=(2, 0), xlabel="Prediction", ylabel="Human label")
        ax.set_xticks([.5, 1.5], ["Kept", "Lost"])
        ax.set_yticks([.5, 1.5], ["Kept", "Lost"])
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6)
        for i, (tag, count) in enumerate(zip(("TP", "FN", "FP", "TN"), (tp, fn, fp, tn))):
            y, x = divmod(i, 2)
            color = "#12665D" if x == y else "#A13E1C"
            ax.add_patch(Rectangle((x, y), 1, 1, fc=color, alpha=.08+.92*count/n))
            ax.text(x+.5, y+.33, tag, ha="center", va="center", fontsize=12)
            ax.text(x+.5, y+.62, str(count), ha="center", va="center", fontsize=24, weight="bold")
        ax.text(.5, -.32, f"Accuracy {pct(acc)}    Precision {pct(prec)}    Recall {pct(rec)}",
                transform=ax.transAxes, ha="center", fontsize=10)
    fig.savefig(RESULTS / "confusion.png", dpi=160)


def main():
    humans = read_csv("human.csv")
    ids = [h["id"] for h in humans]
    if not ids or not all(ids) or len(set(ids)) != len(ids):
        raise ValueError("Expected unique, nonempty human IDs")
    by_id = index_predictions(humans, read_csv("A.csv"))
    rows = [(label(h["human_kept"]), by_id[h["id"]]) for h in humans]
    stats = {
        "Judge": evaluate(rows, lambda r: label(r["meaning_preserved"])),
        "Cosine ≥ 0.85": evaluate(rows, lambda r: float(r["cosine_sim"]) >= .85),
    }
    lines = ["# Agreement with human labels", "",
             f"Version A includes {len(rows)} labeled pairs. Meaning kept is positive.", "",
             "| Predictor | TP | FP | FN | TN | Accuracy | Precision | Recall |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name, (tp, fp, fn, tn, acc, prec, rec) in stats.items():
        lines.append(f"| {name} | {tp} | {fp} | {fn} | {tn} | {pct(acc)} | {pct(prec)} | {pct(rec)} |")
    a, b = (v[4] for v in stats.values())
    winner = "Judge" if a > b else "Cosine ≥ 0.85"
    lines += ["", "Both predictors had equal accuracy." if a == b else
              f"**{winner}** agreed more often with the human labels on this sample.",
              "", "![Confusion matrices](confusion.png)", "",
              "## ID mapping", "",
              "The join uses human IDs. When A.csv lacks IDs, the script matches original and "
              "final texts to completed log entries and assigns IDs in memory.", "",
              "| ID | Text | Noise | Level |", "|---|---|---|---:|"]
    for uid in ids:
        text, noise, level = key(by_id[uid])
        lines.append(f"| {uid} | {text} | {noise} | {level:.0%} |")
    plot(stats, len(rows))
    (RESULTS / "confusion.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
