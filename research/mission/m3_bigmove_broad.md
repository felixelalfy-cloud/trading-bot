# Earnings big-move drift, broad universe (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): earnings BIG-MOVE drift on the broad universe (m3_pead_broad.py events, Nasdaq surprise > 0):
reaction move >= 10% vs 5-10%, by list (pead names / peadw names / rest), 40-day net excess vs SPY, t clustered by month.

| period   | list   | group      |    n |   net_pct |   median |     t |
|:---------|:-------|:-----------|-----:|----------:|---------:|------:|
| 2011-18  | pead   | move>=10%  |   41 |      2.59 |     0.58 |  1.35 |
| 2011-18  | pead   | move 5-10% |  228 |      0.81 |     0.99 |  1.57 |
| 2011-18  | peadw  | move>=10%  |  154 |      2.4  |     1.92 |  3.24 |
| 2011-18  | peadw  | move>=15%  |   45 |      4.38 |     2.52 |  2.75 |
| 2011-18  | peadw  | move 5-10% |  543 |      0.28 |     0.03 |  0.52 |
| 2011-18  | rest   | move>=10%  |  526 |      0.56 |     0.6  |  0.71 |
| 2011-18  | rest   | move>=15%  |  192 |      1.35 |     0.46 |  0.94 |
| 2011-18  | rest   | move 5-10% | 1274 |      0.18 |     0.45 | -1.14 |
| 2019-26  | pead   | move>=10%  |  108 |      2.94 |     1.38 |  1.03 |
| 2019-26  | pead   | move>=15%  |   32 |      4.15 |     2.34 |  0.93 |
| 2019-26  | pead   | move 5-10% |  357 |      0.18 |    -0.01 | -0.27 |
| 2019-26  | peadw  | move>=10%  |  278 |      1.25 |     0.97 |  0.29 |
| 2019-26  | peadw  | move>=15%  |   95 |      2.13 |    -0.12 |  0.46 |
| 2019-26  | peadw  | move 5-10% |  748 |     -1.11 |    -1.43 | -2.44 |
| 2019-26  | rest   | move>=10%  | 1243 |     -0.69 |    -2.16 | -1.05 |
| 2019-26  | rest   | move>=15%  |  548 |     -0.67 |    -2.29 | -0.45 |
| 2019-26  | rest   | move 5-10% | 2003 |     -0.77 |    -1.45 | -1.99 |

Verdict: FAIL for widening. Big moves (>= 10%) drift in large caps (pead/peadw names +2.4..+2.9%, t 1.0-3.2) but NOT in the rest of the
market since 2019 (-0.7%, median -2.2%). Moves 5-10% are ~0 or negative everywhere since 2019. Supports keeping PEAD to the large-cap
lists and leaning on big gaps; no new names.
