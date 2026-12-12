# Beat but gapped down (12 Dec 2026 pm, worker)

edge = x40 minus survivorship baseline.

| set       | events           | per   |   n |   x40 |   edge |   clustered_t |
|:----------|:-----------------|:------|----:|------:|-------:|--------------:|
| live107   | all              | 04-12 | 119 | -0.48 |  -1.56 |         -1.15 |
| live107   | all              | 13-19 | 131 |  0.24 |  -0.35 |         -0.81 |
| live107   | all              | 20-26 | 241 |  1.55 |   1.17 |          1.22 |
| live107   | all              | all   | 491 |  0.71 |   0    |         -0.6  |
| live107   | recovered (held) | 04-12 |  48 |  0.14 |  -0.94 |         -0.24 |
| live107   | recovered (held) | 13-19 |  57 | -0.48 |  -1.07 |         -0.74 |
| live107   | recovered (held) | 20-26 | 109 |  2.15 |   1.77 |          1.51 |
| live107   | recovered (held) | all   | 214 |  1    |   0.29 |          0.3  |
| live107   | not recovered    | 04-12 |  71 | -0.9  |  -1.98 |         -1.43 |
| live107   | not recovered    | 13-19 |  74 |  0.79 |   0.2  |         -0.22 |
| live107   | not recovered    | 20-26 | 132 |  1.06 |   0.68 |          0.78 |
| live107   | not recovered    | all   | 277 |  0.48 |  -0.23 |         -0.61 |
| unseen239 | all              | 04-12 | 228 |  1.43 |  -0.12 |          0.42 |
| unseen239 | all              | 13-19 | 235 |  1.59 |   0.83 |          0.03 |
| unseen239 | all              | 20-26 | 524 |  0.6  |   0.49 |          0.75 |
| unseen239 | all              | all   | 987 |  1.03 |   0.2  |          0.61 |
| unseen239 | recovered (held) | 04-12 | 117 |  0.1  |  -1.45 |         -0.71 |
| unseen239 | recovered (held) | 13-19 | 126 |  1.45 |   0.68 |          0.12 |
| unseen239 | recovered (held) | 20-26 | 267 |  1.63 |   1.52 |          1.02 |
| unseen239 | recovered (held) | all   | 510 |  1.24 |   0.4  |          0.23 |
| unseen239 | not recovered    | 04-12 | 111 |  2.82 |   1.27 |          0.74 |
| unseen239 | not recovered    | 13-19 | 109 |  1.76 |   1    |          0.56 |
| unseen239 | not recovered    | 20-26 | 257 | -0.47 |  -0.58 |         -0.79 |
| unseen239 | not recovered    | all   | 477 |  0.81 |  -0.03 |          0.25 |
## Verdict: FAIL. No edge after the survivorship baseline (pooled clustered t -0.6..0.6); signs flip by period.
