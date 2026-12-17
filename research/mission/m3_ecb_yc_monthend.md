# Euro AAA govt yields: month-end and ECB days (17 Dec 2026, run M)

(a) tme mechanism in euro govt bonds: daily yield change on the last 3 trading days of the month vs other days (index-extension flow
predicts FALLING yields). (b) ECB decision day -1 / day 0 yield change (ecb_dates.csv). Halves 2004-14 / 2015-26, Welch t.
Research only (no tradable euro long-bond route at 1k EUR); confirms or refutes the tme mechanism outside the US.

| tenor   | window    | period   |   n |   mean_bp |   other_bp |     t |
|:--------|:----------|:---------|----:|----------:|-----------:|------:|
| 10Y     | last3     | 2004-14  | 372 |     -0.44 |      -0.08 | -1.73 |
| 10Y     | ecb_day-1 | 2004-14  | 124 |      0.21 |      -0.15 |  1.05 |
| 10Y     | ecb_day0  | 2004-14  | 124 |      0.24 |      -0.15 |  1.02 |
| 10Y     | last3     | 2015-26  | 432 |     -0.27 |       0.14 | -1.99 |
| 10Y     | ecb_day-1 | 2015-26  |  96 |     -0.12 |       0.09 | -0.38 |
| 10Y     | ecb_day0  | 2015-26  |  96 |      0.8  |       0.06 |  1.42 |
| 30Y     | last3     | 2004-14  | 372 |     -0.94 |      -0    | -3.82 |
| 30Y     | ecb_day-1 | 2004-14  | 124 |      0.25 |      -0.15 |  0.8  |
| 30Y     | ecb_day0  | 2004-14  | 124 |      0.09 |      -0.14 |  0.37 |
| 30Y     | last3     | 2015-26  | 432 |     -0.23 |       0.12 | -1.58 |
| 30Y     | ecb_day-1 | 2015-26  |  96 |     -0.57 |       0.09 | -1.21 |
| 30Y     | ecb_day0  | 2015-26  |  96 |      1.09 |       0.04 |  1.88 |
