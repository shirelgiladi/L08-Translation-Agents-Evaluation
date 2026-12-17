# /// script
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""Run four independent round trips at a time. Each stage uses a new Codex session."""

import argparse
import csv
import json
import os
import subprocess
import tempfile
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import judge_tools
import noise

ROOT = Path(__file__).resolve().parent
GRID = [("none", 0), ("char", 0.2), ("char", 0.4), ("word", 0.2), ("word", 0.4)]
FIELDS = ("text noise level cosine_sim levenshtein_sim judge_score meaning_preserved "
          "input_tokens output_tokens cost_usd seconds").split()
LOCK = threading.Lock()


def read(path):
    return path.read_text(encoding="utf-8-sig")


def call(model, prompt, payload):
    # Read-only by itself still permits reads outside the temporary directory.
    cmd = ["codex", "exec", "--model", model, "--json", "--sandbox", "read-only",
           "--skip-git-repo-check", "--ephemeral", "--ignore-user-config"]
    for feature in ("shell_tool", "unified_exec", "apps", "plugins", "computer_use",
                    "multi_agent", "view_image"):
        cmd.extend(["--disable", feature])
    with tempfile.TemporaryDirectory() as cwd:
        proc = subprocess.run(cmd + ["-"], cwd=cwd, capture_output=True, timeout=300,
                              input=(prompt.rstrip() + "\n\n" + payload).encode("utf-8"))
    output = proc.stdout.decode("utf-8")
    if proc.returncode:
        raise RuntimeError(output[-1200:] + proc.stderr.decode("utf-8", "replace")[-600:])
    reply = usage = None
    for line in output.split("\n"):
        if not line.strip():
            continue
        event = json.loads(line)
        item = event.get("item", {})
        if event["type"] == "item.completed" and item["type"] == "agent_message":
            reply = item["text"]
        if event["type"] == "turn.completed":
            usage = event["usage"]
            if "cost_usd" in event:
                usage["cost_usd"] = event["cost_usd"]
    if not reply or not usage:
        raise RuntimeError("Incomplete Codex turn: " + output[-800:])
    return reply, usage


def loop(path, kind, level, prompts, log, run_id):
    start = time.perf_counter()
    case = dict(text=path.name, noise=kind, level=level)
    usages = []

    def record(stage, **data):
        entry = dict(run_id=run_id, **case, seed=42, stage=stage, **data)
        with LOCK:
            print(json.dumps(entry, ensure_ascii=False), file=log, flush=True)

    def step(stage, payload, model="gpt-6.2-sol"):
        try:
            reply, usage = call(model, prompts[stage], payload)
        except Exception as exc:
            record(stage, error=str(exc))
            raise
        record(stage, model=model, output=reply, usage=usage)
        usages.append(usage)
        return reply

    original = read(path)
    transform = {"char": noise.char_noise, "word": noise.word_noise}.get(kind)
    current = transform(original, level, 42) if transform else original
    record("input", original=original, translator_input=current)
    for language in ("fr", "he", "en"):
        current = step("translator-" + language, current)
    cosine = judge_tools.cosine_sim(original, current)
    metrics = dict(cosine_sim=cosine, cosine_dist=1 - cosine,
                   levenshtein_sim=judge_tools.levenshtein_sim(original, current))
    record("metrics", **metrics)
    payload = "Step 1 was already run by the caller. Use the supplied results.\n" + json.dumps(
        dict(ORIGINAL=original, FINAL=current, metrics=metrics), ensure_ascii=False)
    verdict = json.loads(step("judge", payload, "gpt-6.3-astra"))
    score, kept = verdict["score"], verdict["meaning_preserved"]
    if type(score) is not int or not 1 <= score <= 5 or type(kept) is not bool:
        raise ValueError(f"Invalid verdict for {case}: {verdict}")
    costs = [u.get("cost_usd") for u in usages]
    return dict(**case, cosine_sim=cosine, levenshtein_sim=metrics["levenshtein_sim"],
                judge_score=score, meaning_preserved=kept,
                input_tokens=sum(u["input_tokens"] for u in usages),
                output_tokens=sum(u["output_tokens"] for u in usages),
                cost_usd=sum(costs) if None not in costs else "N/A",
                seconds=round(time.perf_counter() - start, 3))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", choices=["A", "B"], required=True)
    parser.add_argument("--resume", action="store_true", help="Skip cases already in this version's CSV")
    args = parser.parse_args()
    version = args.version
    versions = ROOT / "versions"
    prompts = {name: read(versions / version / f"{name}.md")
               for name in ("translator-fr", "translator-he", "translator-en")}
    prompts["judge"] = read(versions / "judge.md")
    cases = [(p, k, n) for p in sorted((ROOT / "texts").glob("t*.txt")) for k, n in GRID]
    if not cases:
        parser.error("No texts/t*.txt files found")
    for folder in ("runs", "results"):
        (ROOT / folder).mkdir(exist_ok=True)
    result = ROOT / "results" / f"{version}.csv"
    if args.resume and result.exists():
        with result.open(encoding="utf-8", newline="") as prior:
            done = {(r["text"], r["noise"], float(r["level"])) for r in csv.DictReader(prior)}
        cases = [(p, k, n) for p, k, n in cases if (p.name, k, n) not in done]
    cache = Path.home() / ".cache/huggingface/hub"
    if any(cache.glob("models--sentence-transformers--paraphrase-multilingual-MiniLM-L12-v2/snapshots/*/model.safetensors")):
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
    judge_tools._model()  # Load once before starting the worker threads and timers.
    run_id = uuid.uuid4().hex
    with (ROOT / "runs" / f"log-{version}.jsonl").open("a", encoding="utf-8") as log, \
         result.open("a" if args.resume else "w", newline="", encoding="utf-8") as out, \
         ThreadPoolExecutor(max_workers=4) as pool:
        writer = csv.DictWriter(out, fieldnames=FIELDS)
        if not out.tell():
            writer.writeheader()
        jobs = [pool.submit(loop, *case, prompts, log, run_id) for case in cases]
        try:
            for i, job in enumerate(as_completed(jobs), 1):
                row = job.result()
                writer.writerow(row)
                out.flush()
                print(f"{i}/{len(jobs)}", row["text"], row["noise"], row["level"], flush=True)
        finally:
            for job in jobs:
                job.cancel()

if __name__ == "__main__":
    main()
