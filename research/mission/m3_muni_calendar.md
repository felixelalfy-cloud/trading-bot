# Municipal bond calendar windows (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): municipal bond calendar flows. Munis get coupon/redemption cash on the 1st and 15th and a big
reinvestment season in Jun-Aug (more maturities than new issues). Pre-registered windows on MUB (2008+), also VTEB/HYD/TFI/SHM:
 A last 3 trading days (tme analog), B first 3 trading days, C trading days 13-16 of the month, D June-August hold.
Window returns vs all other days, daily excess mean and Welch t, per period 2008-15 / 2016-26. Cost 0.03%/side for the window
sleeve stats. Pass = sleeve Sharpe >= 0.8 and t >= 2 in BOTH periods.

| sym   | window     | period   |   win_bp |   other_bp |   diff_t |   sleeve_sharpe |   sleeve_t |
|:------|:-----------|:---------|---------:|-----------:|---------:|----------------:|-----------:|
| MUB   | A_last3    | 2008-15  |     2.2  |       1.65 |     0.27 |            0.04 |       0.11 |
| MUB   | A_last3    | 2016-26  |     2.51 |       0.47 |     1.73 |            0.15 |       0.51 |
| MUB   | B_first3   | 2008-15  |     1.04 |       1.84 |    -0.38 |           -0.17 |      -0.49 |
| MUB   | B_first3   | 2016-26  |     3.02 |       0.38 |     1.87 |            0.25 |       0.82 |
| MUB   | C_mid13_16 | 2008-15  |     0.83 |       1.94 |    -0.47 |           -0.11 |      -0.31 |
| MUB   | C_mid13_16 | 2016-26  |    -1.55 |       1.31 |    -1.7  |           -0.59 |      -1.95 |
| MUB   | D_JunAug   | 2008-15  |     1.51 |       1.81 |    -0.17 |            0.37 |       1.04 |
| MUB   | D_JunAug   | 2016-26  |     1.25 |       0.59 |     0.66 |            0.56 |       1.84 |
| TFI   | A_last3    | 2008-15  |     3.85 |       1.52 |     0.93 |            0.29 |       0.83 |
| TFI   | A_last3    | 2016-26  |     2.1  |       0.35 |     1.41 |            0.03 |       0.09 |
| TFI   | B_first3   | 2008-15  |     0.76 |       2.04 |    -0.55 |           -0.21 |      -0.59 |
| TFI   | B_first3   | 2016-26  |     4.12 |       0.01 |     2.73 |            0.47 |       1.55 |
| TFI   | C_mid13_16 | 2008-15  |     1.76 |       1.88 |    -0.03 |            0.03 |       0.08 |
| TFI   | C_mid13_16 | 2016-26  |    -1.88 |       1.19 |    -2.31 |           -0.89 |      -2.95 |
| TFI   | D_JunAug   | 2008-15  |     1.55 |       1.96 |    -0.21 |            0.36 |       1.02 |
| TFI   | D_JunAug   | 2016-26  |     1.25 |       0.38 |     0.84 |            0.53 |       1.76 |
| HYD   | A_last3    | 2008-15  |     5.64 |       2.99 |     0.88 |            0.51 |       1.33 |
| HYD   | A_last3    | 2016-26  |     6.11 |       0.69 |     1.37 |            0.35 |       1.14 |
| HYD   | B_first3   | 2008-15  |    -1.39 |       4.15 |    -1.96 |           -0.51 |      -1.33 |
| HYD   | B_first3   | 2016-26  |     3.57 |       1.12 |     0.89 |            0.22 |       0.73 |
| HYD   | C_mid13_16 | 2008-15  |     7.71 |       2.34 |     1.71 |            0.81 |       2.13 |
| HYD   | C_mid13_16 | 2016-26  |    -2.6  |       2.43 |    -1.09 |           -0.29 |      -0.95 |
| HYD   | D_JunAug   | 2008-15  |    -0.2  |       4.63 |    -1.53 |           -0.03 |      -0.07 |
| HYD   | D_JunAug   | 2016-26  |     2.04 |       1.27 |     0.33 |            0.5  |       1.64 |
| SHM   | A_last3    | 2008-15  |     2.16 |       0.78 |     0.92 |            0.04 |       0.12 |
| SHM   | A_last3    | 2016-26  |     1.07 |       0.42 |     0.89 |           -0.47 |      -1.55 |
| SHM   | B_first3   | 2008-15  |     1.03 |       0.97 |     0.03 |           -0.16 |      -0.46 |
| SHM   | B_first3   | 2016-26  |     2.6  |       0.16 |     3.24 |            0.3  |       0.98 |
| SHM   | C_mid13_16 | 2008-15  |     1.23 |       0.92 |     0.18 |           -0.06 |      -0.17 |
| SHM   | C_mid13_16 | 2016-26  |    -1.37 |       0.96 |    -2.36 |           -0.96 |      -3.19 |
| SHM   | D_JunAug   | 2008-15  |     1.16 |       0.91 |     0.24 |            0.59 |       1.68 |
| SHM   | D_JunAug   | 2016-26  |     1.28 |       0.25 |     1.68 |            1.09 |       3.59 |
| VTEB  | A_last3    | 2016-26  |     2.89 |       0.44 |     2.13 |            0.29 |       0.96 |
| VTEB  | B_first3   | 2016-26  |     3.3  |       0.37 |     2.13 |            0.33 |       1.09 |
| VTEB  | C_mid13_16 | 2016-26  |    -1.67 |       1.38 |    -1.79 |           -0.61 |      -2.02 |
| VTEB  | D_JunAug   | 2016-26  |     1.31 |       0.62 |     0.67 |            0.6  |       2    |



Verdict: FAIL. No MUB window passes in both periods (best sleeve Sharpe 0.56, Jun-Aug since 2016, t 1.8). Since 2016 all munis show
first-3-days up (+3..4 bp/day vs ~0, t 1.9-3.2) and days 13-16 down (t -1.7..-2.4), but not in 2008-15 and after 0.03%/side the
sleeves stay < 0.5 Sharpe (muni daily moves are tiny). Not added. Watch only: muni first-3-days; re-check mid-2027.
