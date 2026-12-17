# Early IPO drift (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): early IPO drift. Buy at the close of the 1st (or 5th) trading day, hold 20 trading days, vs IWM.
Split by first-day pop (close / offer - 1): < 0, 0-25%, >= 25%. Data: Nasdaq IPO calendar + yfinance (m3_ipo_lockup universe).
Survivorship: IPOs without Yahoo data drop (later delisted/renamed) - smaller bias at a 1-month horizon than in m3_ipo_longrun.
Cost 0.30% round trip (new listings have wide spreads). Pass = mean net excess > 0 with t >= 2 in both 2010-17 and 2018-26.

| period   |   entry_day | group     |   n |   net_excess_pct |   median_pct |   t_month |
|:---------|------------:|:----------|----:|-----------------:|-------------:|----------:|
| 2010-17  |           1 | all       | 262 |             6.96 |         0.68 |      1.46 |
| 2010-17  |           1 | pop<0     | 150 |            11.08 |         0.76 |      1.24 |
| 2010-17  |           1 | pop 0-25% |  43 |             3.51 |         2.04 |      1.5  |
| 2010-17  |           1 | pop>=25%  |  67 |             0.32 |        -0.97 |      0.52 |
| 2010-17  |           5 | all       | 262 |             0.58 |        -0.34 |      0.15 |
| 2010-17  |           5 | pop<0     | 150 |             0.8  |        -0.26 |     -0.19 |
| 2010-17  |           5 | pop 0-25% |  43 |             0.93 |         0.33 |      0.38 |
| 2010-17  |           5 | pop>=25%  |  67 |             0.22 |        -1.1  |     -0.2  |
| 2018-26  |           1 | all       | 595 |             2.63 |        -1.6  |      1.08 |
| 2018-26  |           1 | pop<0     | 160 |             1.08 |        -0.93 |     -0.07 |
| 2018-26  |           1 | pop 0-25% | 171 |             1.75 |        -1.91 |      0.59 |
| 2018-26  |           1 | pop>=25%  | 261 |             4.38 |        -2.09 |      1.06 |
| 2018-26  |           5 | all       | 593 |             1.1  |        -1.71 |      0.92 |
| 2018-26  |           5 | pop<0     | 159 |            -0.59 |        -1.83 |     -0.79 |
| 2018-26  |           5 | pop 0-25% | 171 |             1.19 |        -1.52 |      0.61 |
| 2018-26  |           5 | pop>=25%  | 260 |             2.25 |        -1.64 |      1.07 |

Verdict: FAIL. Means are positive but carried by a few huge winners (medians -2..+2%), month-clustered t 1.5 / 1.1 at best, nothing at
day-5 entry. Note: 'pop<0' is inflated by offer prices that do not match Yahoo's split-adjusted first close. Not tradable.
