# CEF discount weekly sleeve - robustness (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): robustness of the CEF discount weekly sleeve (m3_cef_discount.py, W passed both periods).
Checks: cost 0.10/0.20/0.30%/side, signal lag 1/2/3 days, pick share 10/20/33%, z lookback 126/252/504, rebalance weekday Mon..Fri,
and raw discount level (D below its 252d mean, not z). Edge = cheap - EW, Sharpe / t per period.

| variant                             |   06-15 sh |   06-15 t |   16-26 sh |   16-26 t |   16-26 ex2020 sh |   16-26 ex2020 t |
|:------------------------------------|-----------:|----------:|-----------:|----------:|------------------:|-----------------:|
| base W fri, 0.10%, lag1, 20%, lb252 |       1.43 |      4.51 |       0.96 |      3.18 |              0.75 |             2.38 |
| cost 0.20%                          |       0.85 |      2.68 |       0.32 |      1.05 |              0.06 |             0.18 |
| cost 0.30%                          |       0.28 |      0.89 |      -0.31 |     -1.01 |             -0.61 |            -1.93 |
| lag 2                               |       0.94 |      2.97 |       0.39 |      1.28 |              0.59 |             1.86 |
| lag 3                               |       0.81 |      2.56 |       0.4  |      1.31 |              0.41 |             1.31 |
| share 0.1                           |       0.86 |      2.73 |       0.67 |      2.23 |              0.55 |             1.73 |
| share 0.33                          |       1.64 |      5.19 |       1.38 |      4.58 |              1.19 |             3.77 |
| lookback 126                        |       1.78 |      5.64 |       1.38 |      4.55 |              1.28 |             4.02 |
| lookback 504                        |       1.38 |      4.36 |       1.02 |      3.37 |              0.85 |             2.67 |
| weekday 0                           |       1.48 |      4.67 |       1.05 |      3.46 |              0.98 |             3.1  |
| weekday 1                           |       1.19 |      3.76 |       1.15 |      3.8  |              1.07 |             3.36 |
| weekday 2                           |       1.38 |      4.38 |       0.96 |      3.16 |              0.86 |             2.69 |
| weekday 3                           |       1.34 |      4.23 |       0.85 |      2.81 |              1.01 |             3.17 |
| raw discount gap (not z)            |       1.34 |      4.23 |       0.67 |      2.22 |              0.71 |             2.23 |
