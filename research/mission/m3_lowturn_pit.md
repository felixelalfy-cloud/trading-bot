# Low-turnover stock anomalies on point-in-time S&P 500 (17 Dec 2026, run M)

ltrev = bottom decile of the 36-month return skipping the last 12 (DeBondt-Thaler long-term reversal, t-1008..t-252),
rev1m = bottom decile of last-month return (1-month reversal), fip = 'frog in the pan' smooth momentum: top 12-1 tercile, then the
fifth with the most positive days (Da-Gurun-Warachka). Needs >= 1010 days for ltrev (else excluded). Same pass rule.
Original doc of the copied script: re-check of stock momentum on POINT-IN-TIME S&P 500 members (12 Dec test was 'not proven, survivorship').
Monthly at the last close: rank members (>= 260 days of data) by 12-1 month return (skip last month) and by 6-1; hold the top
decile equal weight for one month. Benchmark = equal-weight of all members (same data, same survivorship). Cost 0.10% per unit
of one-way turnover. Also the 'MAX' lottery effect: bottom decile by max daily return of the last month vs all.
Delisted inside a month: last price carried (return to delisting). Pass = excess t >= 2 and Sharpe of excess >= 0.5 in both
2005-14 and 2015-26 (alpha vs EW, monthly).

| rule   | period   |   months |   excess_pct_yr |     t |   ex_sharpe |   sharpe |   ew_sharpe |   maxdd |
|:-------|:---------|---------:|----------------:|------:|------------:|---------:|------------:|--------:|
| ltrev  | 2005-14  |      119 |             3.1 |  0.75 |        0.24 |     0.61 |        0.81 |   -57.5 |
| ltrev  | 2015-26  |      144 |            -0.8 | -0.24 |       -0.07 |     0.53 |        0.78 |   -43   |
| rev1m  | 2005-14  |      119 |            -0.3 | -0.07 |       -0.02 |     0.57 |        0.81 |   -65.6 |
| rev1m  | 2015-26  |      144 |             0.2 |  0.05 |        0.01 |     0.53 |        0.78 |   -40   |
| fip    | 2005-14  |      119 |            -4.6 | -1.31 |       -0.42 |     0.53 |        0.81 |   -52.4 |
| fip    | 2015-26  |      144 |            -1   | -0.34 |       -0.1  |     0.71 |        0.78 |   -20.5 |

Per year (%):

|   month |    ew |   ltrev |   rev1m |   fip |
|--------:|------:|--------:|--------:|------:|
|    2005 |  17.5 |     0   |    20.4 |  24   |
|    2006 |  19.3 |     0   |    22.2 |   9.8 |
|    2007 |   7   |     0   |   -14.5 |  11.8 |
|    2008 | -35.2 |   -42.4 |   -43.2 | -38.1 |
|    2009 |  48.5 |    93.3 |    71.8 |  11.3 |
|    2010 |  23.5 |    31.9 |    33.8 |  12.1 |
|    2011 |   2.2 |   -16   |    -2.4 |   7.5 |
|    2012 |  19.5 |    21.5 |    21.8 |   8.1 |
|    2013 |  37.9 |    56.7 |    42   |  38.3 |
|    2014 |  14.7 |     9.2 |     3.9 |  14.6 |
|    2015 |  -1.4 |   -14.7 |    -5.2 |   4.7 |
|    2016 |  16.4 |    32.1 |    20   |   7.7 |
|    2017 |  21.2 |    11.4 |    11.5 |  21.8 |
|    2018 |  -6.6 |   -16   |   -10.2 |  -6.7 |
|    2019 |  31.5 |    13   |    43.2 |  32.6 |
|    2020 |  14   |     7.4 |    14.7 |  19.1 |
|    2021 |  30.2 |    32.6 |    41.7 |  19.2 |
|    2022 | -12.3 |     1.7 |   -22.8 |  -8.3 |
|    2023 |  17.5 |    15.4 |    32.9 |  12.1 |
|    2024 |  14.7 |    12.5 |    -0.1 |  23.1 |
|    2025 |  14.3 |     6.8 |     2   |   2.1 |
|    2026 |  12.8 |    27.6 |    18   |   9.7 |

Note: ltrev has no picks before 2008 (closes start 2004, needs 1010 days) -> its 2005-14 row is really 2008-14.
