# Round-trip translation evaluation

## Setup

Three independent `gpt-6.2-sol` translators took English → French → Hebrew → English. A used direct instructions. B added a silent check for names, numbers, dates and negations. A separate `gpt-6.3-astra` judge saw only the original, final and similarity scores.

Four [texts](texts/) covered research, news, idioms and a backup report. Each version ran 20 cases, with clean input or 20% or 40% character or word noise applied before French only (seed 42).

## Results

| Version | Mean judge (1–5) | Mean cosine | Mean Levenshtein | Judge marked kept |
|---|---:|---:|---:|---:|
| [A](results/A.csv) | 2.70 | 0.759 | 0.686 | 7/20 |
| [B](results/B.csv) | 2.65 | 0.757 | 0.673 | 8/20 |

[Word noise](results/noise-A.png) hurt all three A scores more than character noise at both levels. Against [10 human labels](results/confusion.md), the judge agreed 10/10 times and cosine ≥ 0.85 agreed 8/10. The [paired test](results/ab.md) found no significant improvement for B in judge score (p = 0.878) or cosine (p = 0.575).

## When metrics mislead

- **Cosine** reached 0.945 even when outdated records became erroneous reports.
- **Levenshtein** penalizes paraphrases, giving the clean library story 0.665 despite human acceptance.
- **Judge** marked that story as preserved even though Mira Velden became Mira Valdan.

## 10/90 audit

Product counts first-attempt A translations. Testing counts A judges, A reruns and all B calls once.

| Token source | Product | Testing | Total | USD per group |
|---|---:|---:|---:|---|
| CSV rows | 733,258 | 1,257,206 | 1,990,464 | N/A |
| All recorded calls | 745,998 | 1,395,203 | 2,141,201 | N/A |

The [A](runs/log-A.jsonl) and [B](runs/log-B.jsonl) logs split the CSV totals by role and add 150,737 tokens from omitted attempts. Recorded usage split **35% product / 65% testing**. Six timed-out calls lack token counts, and neither CSV reports dollar costs.

## Limits and homework

Only four texts, ten human labels for A and one repeat per condition limit generalization. Next, add unseen texts, repeat across seeds and have two blinded readers label both versions, scoring names and negations separately.
