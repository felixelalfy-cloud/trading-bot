# Insider-buy clusters on all US names incl. small/mid caps (12 Dec 2026, worker) - FAIL

Events: 13,526 clusters (>= 2 officer/director buyers in 30 days, >= 100k that day, price >= 5), 4,917 names, 2006-2026q1. Entry next close after filing, excess vs IWM.

## Price coverage by year (share of events with yfinance prices; missing = mostly delisted)
|      |   2006 |   2007 |    2008 |   2009 |   2010 |   2011 |   2012 |   2013 |   2014 |   2015 |   2016 |   2017 |   2018 |   2019 |   2020 |   2021 |   2022 |   2023 |   2024 |   2025 |   2026 |
|:-----|-------:|-------:|--------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| size | 664    | 992    | 1036    | 392    | 412    |  717   |  504   | 515    | 692    | 796    | 657    | 595    | 766    | 672    | 901    | 723    | 689    | 593    | 452    | 604    | 154    |
| mean |   0.24 |   0.26 |    0.31 |   0.36 |   0.32 |    0.4 |    0.4 |   0.41 |   0.38 |   0.42 |   0.43 |   0.42 |   0.52 |   0.52 |   0.61 |   0.59 |   0.69 |   0.75 |   0.84 |   0.88 |   0.92 |

## Excess vs IWM (winsorized -90%..+300%)
|   hold | per     | group         |    n |   mean_pct |   med_pct |   hit |   t_month |
|-------:|:--------|:--------------|-----:|-----------:|----------:|------:|----------:|
|     20 | 2006-15 | all clusters  | 2309 |       0.47 |      0.02 |    50 |      1.42 |
|     20 | 2006-15 | >= 3 insiders |  958 |       0.84 |      0.41 |    52 |      1.85 |
|     20 | 2006-15 | value >= 500k |  695 |       0.05 |     -0.86 |    46 |      0.39 |
|     20 | 2016-26 | all clusters  | 4218 |       0    |     -0.15 |    49 |      1.23 |
|     20 | 2016-26 | >= 3 insiders | 1604 |       0.06 |     -0.04 |    50 |      1.74 |
|     20 | 2016-26 | value >= 500k | 1625 |      -0.17 |     -0.13 |    49 |      1.13 |
|     60 | 2006-15 | all clusters  | 2309 |       1.34 |      0.25 |    51 |      2.44 |
|     60 | 2006-15 | >= 3 insiders |  958 |       1.9  |      0.29 |    51 |      1.71 |
|     60 | 2006-15 | value >= 500k |  695 |       1.27 |     -0.27 |    49 |      1.58 |
|     60 | 2016-26 | all clusters  | 4218 |       0.22 |     -1.04 |    48 |     -0    |
|     60 | 2016-26 | >= 3 insiders | 1604 |       0.47 |     -0.75 |    48 |      1.05 |
|     60 | 2016-26 | value >= 500k | 1625 |       0.08 |     -1.59 |    47 |     -0.4  |

Verdict: even with survivorship bias in its favour (only 24-45% of 2006-17 events have prices; delisted names missing), 2016-26 shows nothing: 60d +0.2% (t 0.0), >= 3 insiders +0.5% (t 1.05), big buys +0.1% (t -0.4). 2006-15 only t 2.4 at 60d. Insider buying is no longer a usable edge in liquid names. FAIL; insider path closed.
