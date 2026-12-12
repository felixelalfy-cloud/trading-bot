# Cboe equity put/call ratio and SKEW as timing signals (12 Dec 2026, worker) - FAIL

Data: cdn.cboe.com equitypc.csv (Nov 2006 - Oct 2019 only, file no longer updated), SKEW_History.csv (1990-2026, follow the 307 redirect).

| signal     | sym   |   h | per     |   n |   corr |     t |   fwd_hi_pct |   fwd_rest_pct |
|:-----------|:------|----:|:--------|----:|-------:|------:|-------------:|---------------:|
| equity P/C | SPY   |   5 | 2007-12 | 271 |  0.011 |  0.18 |         0.72 |           0.03 |
| equity P/C | SPY   |   5 | 2013-19 | 341 |  0.156 |  2.92 |         0.56 |           0.23 |
| equity P/C | SPY   |  20 | 2007-12 |  68 |  0.134 |  1.1  |         3.23 |          -0.16 |
| equity P/C | SPY   |  20 | 2013-19 |  86 |  0.05  |  0.46 |         0.58 |           1.14 |
| equity P/C | QQQ   |   5 | 2007-12 | 271 | -0.003 | -0.05 |         0.59 |           0.16 |
| equity P/C | QQQ   |   5 | 2013-19 | 341 |  0.169 |  3.15 |         0.86 |           0.3  |
| equity P/C | QQQ   |  20 | 2007-12 |  68 |  0.141 |  1.15 |         4.02 |           0.22 |
| equity P/C | QQQ   |  20 | 2013-19 |  86 |  0.032 |  0.3  |         0.72 |           1.54 |
| SKEW       | SPY   |   5 | 1992-08 | 761 | -0.016 | -0.45 |         0.2  |           0.15 |
| SKEW       | SPY   |   5 | 2009-26 | 902 | -0.045 | -1.36 |         0.07 |           0.36 |
| SKEW       | SPY   |  20 | 1992-08 | 191 | -0.09  | -1.24 |         0.15 |           0.67 |
| SKEW       | SPY   |  20 | 2009-26 | 225 | -0.12  | -1.81 |        -0.38 |           1.67 |
| SKEW       | QQQ   |   5 | 1992-08 | 493 | -0.03  | -0.66 |         0.05 |           0.03 |
| SKEW       | QQQ   |   5 | 2009-26 | 902 | -0.03  | -0.91 |         0.24 |           0.44 |
| SKEW       | QQQ   |  20 | 1992-08 | 124 |  0.011 |  0.12 |         0.31 |          -0.2  |
| SKEW       | QQQ   |  20 | 2009-26 | 225 | -0.093 | -1.4  |         0.21 |           2.02 |

Verdict: put/call contrarian works only in 2013-19 (5-day t 2.9-3.2), nothing in 2007-12, and the free daily file stopped in 2019 -> not usable live. High SKEW -> weaker next 20 days in both eras for SPY (t -1.2 / -1.8), too weak. FAIL.
