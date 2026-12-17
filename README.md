# L08 Translation Agents Evaluation

This study evaluates how well a three-agent system preserves meaning through an English → French → Hebrew → English round trip. It examines sensitivity to input noise, tests whether a prompt-level fidelity check improves translation, and compares automated judgments with human labels. The [evaluation report](evals.md) documents the results, and the [prompt record](prompts.md) documents the experimental instructions.

## Architecture and methodology

Each translation leg runs in a fresh Codex session using `gpt-6.2-sol` and receives only the text from the preceding stage. Version A uses direct translation instructions. Version B adds a silent check for names, numbers, dates, and negations. A separate `gpt-6.3-astra` judge receives only the clean original, the final English translation, and the computed similarity scores. It assigns a score from 1 to 5 and records whether meaning was preserved.

The [test set](texts/) contains four English texts covering research, news, idioms, and a factual backup report. Each prompt version runs all four texts under five conditions, for 20 cases per version. Noise is seeded with 42 and applied only before the English-to-French leg.

| Condition | Levels | Transformation |
| --- | --- | --- |
| Clean | 0% | Original English input |
| Character noise | 20%, 40% | Deletions, adjacent swaps, or keyboard-neighbor substitutions at sampled letter positions |
| Word noise | 20%, 40% | Replacement of sampled words with words from a fixed list |

The analysis compares the clean original and final English using multilingual MiniLM embedding cosine similarity and normalized Levenshtein similarity. The A/B analysis pairs cases by text, noise type, and level and uses a one-sided sign-flip test for improvement. The human comparison uses ten Version A labels.

## Repository structure

| Path | Contents |
| --- | --- |
| [`.codex/agents/`](.codex/agents/) | Codex agent definitions |
| [`versions/`](versions/) | Versioned translator prompts and shared judge prompt used by the runner |
| [`texts/`](texts/) | Four source texts |
| [`runs/`](runs/) | Run records and per-call logs |
| [`results/`](results/) | Evaluation CSVs, human labels, analysis reports, and charts |
| [`screenshots/`](screenshots/) | Screenshots of the workflow and results |
| [`run_loop.py`](run_loop.py), [`noise.py`](noise.py), [`judge_tools.py`](judge_tools.py) | Experiment runner, noise generator, and similarity metrics |
| [`ab_test.py`](ab_test.py), [`confusion.py`](confusion.py), [`plot.py`](plot.py) | Paired test, human-label comparison, and noise chart |

## Installation and reproduction

Open a terminal in the repository root. Use Python 3 with pip and install the dependencies into a virtual environment. The following setup uses PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install sentence-transformers rapidfuzz matplotlib
```

The experiment runner also requires an authenticated Codex CLI on `PATH` with access to both named models. The similarity scorer needs access to download `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` if the model is absent from the local cache.

Run the analyses against the checked-in CSVs with the following commands. These scripts regenerate the reports and charts in `results/`.

```powershell
python ab_test.py
python confusion.py
python plot.py
```

Run the full experiments in a separate checkout to preserve the published artifacts. Each command overwrites its version’s result CSV and appends to its JSONL log. Add `--resume` to skip cases already present in that version’s CSV.

```powershell
python run_loop.py --version A
python run_loop.py --version B
```

## Main findings

| Version | Mean judge score (1–5) | Mean cosine | Mean Levenshtein | Meaning preserved by judge |
| --- | ---: | ---: | ---: | ---: |
| [A](results/A.csv) | 2.70 | 0.759 | 0.686 | 7/20 |
| [B](results/B.csv) | 2.65 | 0.757 | 0.673 | 8/20 |

- **A/B test.** Version B showed no statistically significant improvement in judge score (p = 0.878) or cosine similarity (p = 0.575). [Paired test report](results/ab.md)
- **Human evaluation.** The judge agreed with all 10 human labels for Version A. A cosine threshold of 0.85 agreed with 8 of 10. [Human comparison report](results/confusion.md) · [Confusion matrices](results/confusion.png)
- **Noise comparison.** In Version A, word noise lowered the mean judge score, cosine similarity, and Levenshtein similarity more than character noise at both tested levels. [Noise comparison chart](results/noise-A.png)
- **Token usage.** The CSV rows totaled 1,990,464 tokens. All recorded calls totaled 2,141,201 tokens, split approximately 35% product (first-attempt A translations) and 65% testing (A judges, A reruns, and all B calls). Six timed-out calls lack token counts, and the CSVs contain no dollar costs. [Token audit](evals.md#1090-audit) · [Version A breakdown](results/tokens/tokens-A.md) · [Version B breakdown](results/tokens/tokens-B.md)

## Limitations

Four texts, one run per text and condition in each version, one noise seed, and ten human labels for Version A limit generalization. Cosine similarity can remain high despite changes in meaning, Levenshtein similarity penalizes valid paraphrases, and the judge accepted a translation containing a changed name. The [evaluation report](evals.md#when-metrics-mislead) gives examples of all three failure modes.
