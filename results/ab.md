# Version B versus version A

**H0** — B is no better than A for each metric (population mean B − A ≤ 0).

20 pairs matched by text, noise and level · 10,000 random sign flips per metric · seed 0 · one-sided alternative B > A · α = 0.05

Effect size = mean(B − A) / sample SD(B − A). Monte Carlo p = (draws at least as large as observed + 1) / (total draws + 1).

| Metric | Mean A | Mean B | Mean B − A | One-sided p | Effect size |
|---|---:|---:|---:|---:|---:|
| judge_score | 2.70000 | 2.65000 | -0.05000 | 0.8778 | -0.1269 |
| cosine_sim | 0.75924 | 0.75741 | -0.00183 | 0.5749 | -0.0486 |

Neither metric showed a statistically significant improvement for B over A.
