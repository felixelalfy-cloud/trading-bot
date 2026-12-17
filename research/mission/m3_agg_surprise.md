# Aggregate earnings surprise -> next-month market (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): aggregate earnings surprise as a market timer (Kothari-Lewellen-Warner 2006: aggregate earnings news
predicts market returns NEGATIVELY / no positive drift). NEW data: Nasdaq earnings history (>= 5 estimates). Monthly: median surprise %
and share of beats over releases in the trailing 63 calendar days, at month-end -> next-month SPY / QQQ return. OLS slope t,
plus a tercile split (thresholds from the trailing 36 months only). Periods 2011-18 / 2019-26.

| period   | signal   | asset   |   months |   slope_pct_per_sd |     t |   low_tercile_next |   high_tercile_next |
|:---------|:---------|:--------|---------:|-------------------:|------:|-------------------:|--------------------:|
| 2011-18  | mean     | SPY     |       96 |              -0.31 | -0.91 |               0.59 |                0.94 |
| 2011-18  | mean     | QQQ     |       96 |              -0.42 | -1.03 |               0.63 |                1.4  |
| 2011-18  | beat     | SPY     |       96 |              -0.45 | -1.31 |               1.42 |                1.22 |
| 2011-18  | beat     | QQQ     |       96 |              -0.6  | -1.46 |               1.7  |                1.49 |
| 2019-26  | mean     | SPY     |       95 |               0.36 |  0.75 |               0.9  |                1.68 |
| 2019-26  | mean     | QQQ     |       95 |               0.22 |  0.36 |               1.61 |                1.78 |
| 2019-26  | beat     | SPY     |       95 |              -0.13 | -0.27 |               1.74 |                1.78 |
| 2019-26  | beat     | QQQ     |       95 |              -0.44 | -0.73 |               2.63 |                1.96 |

Verdict: FAIL. Slopes small and insignificant (|t| <= 1.5), sign of the mean-surprise slope flips between periods; beat share slightly
negative in both (t -1.3/-1.5 and -0.3/-0.7), in line with KLW but far from tradable.
