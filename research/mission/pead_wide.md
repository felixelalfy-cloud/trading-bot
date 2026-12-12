# PEAD on 246 UNSEEN stocks (20226 events, 2003-01-07..2026-12-09)

Excess vs SPY per trade in %, after 0.10% round trip. Rule fixed in advance (same as the live paper rule).

## hold 20d

| rule                         | period    |     n |   mean |    t |   win |
|:-----------------------------|:----------|------:|-------:|-----:|------:|
| ALL events (baseline)        | 2004-2012 |  6808 |   0.33 | 3.68 |    51 |
| ALL events (baseline)        | 2013-2019 |  6112 |   0.34 | 4.46 |    52 |
| ALL events (baseline)        | 2020-2026 |  6625 |   0.19 | 1.86 |    49 |
| ALL events (baseline)        | ALL       | 19545 |   0.29 | 5.42 |    50 |
| gap>=3 held surprise>0       | 2004-2012 |   691 |   0.39 | 1.38 |    50 |
| gap>=3 held surprise>0       | 2013-2019 |   556 |   0.61 | 2.47 |    54 |
| gap>=3 held surprise>0       | 2020-2026 |   658 |   0.21 | 0.59 |    48 |
| gap>=3 held surprise>0       | ALL       |  1905 |   0.39 | 2.23 |    51 |
| LIVE: gap>=5 held surprise>0 | 2004-2012 |   369 |   1.1  | 2.6  |    54 |
| LIVE: gap>=5 held surprise>0 | 2013-2019 |   266 |   0.96 | 2.32 |    56 |
| LIVE: gap>=5 held surprise>0 | 2020-2026 |   372 |   0.38 | 0.81 |    51 |
| LIVE: gap>=5 held surprise>0 | ALL       |  1007 |   0.8  | 3.1  |    53 |
| gap>=5 held, any surprise    | 2004-2012 |   391 |   0.74 | 1.69 |    52 |
| gap>=5 held, any surprise    | 2013-2019 |   280 |   1.04 | 2.56 |    57 |
| gap>=5 held, any surprise    | 2020-2026 |   396 |   0.26 | 0.58 |    50 |
| gap>=5 held, any surprise    | ALL       |  1067 |   0.64 | 2.52 |    53 |

## hold 40d

| rule                         | period    |     n |   mean |     t |   win |
|:-----------------------------|:----------|------:|-------:|------:|------:|
| ALL events (baseline)        | 2004-2012 |  6808 |   1.05 |  8.02 |    53 |
| ALL events (baseline)        | 2013-2019 |  6112 |   0.58 |  5.52 |    52 |
| ALL events (baseline)        | 2020-2026 |  6428 |  -0.47 | -3.17 |    45 |
| ALL events (baseline)        | ALL       | 19348 |   0.39 |  5.24 |    50 |
| gap>=3 held surprise>0       | 2004-2012 |   691 |   1.16 |  2.82 |    53 |
| gap>=3 held surprise>0       | 2013-2019 |   556 |   0.42 |  1.29 |    52 |
| gap>=3 held surprise>0       | 2020-2026 |   641 |  -0.24 | -0.47 |    48 |
| gap>=3 held surprise>0       | ALL       |  1888 |   0.47 |  1.9  |    51 |
| LIVE: gap>=5 held surprise>0 | 2004-2012 |   369 |   2.29 |  3.77 |    59 |
| LIVE: gap>=5 held surprise>0 | 2013-2019 |   266 |   0.82 |  1.5  |    53 |
| LIVE: gap>=5 held surprise>0 | 2020-2026 |   367 |   0.36 |  0.51 |    49 |
| LIVE: gap>=5 held surprise>0 | ALL       |  1002 |   1.19 |  3.21 |    54 |
| gap>=5 held, any surprise    | 2004-2012 |   391 |   1.83 |  2.99 |    58 |
| gap>=5 held, any surprise    | 2013-2019 |   280 |   0.95 |  1.77 |    53 |
| gap>=5 held, any surprise    | 2020-2026 |   390 |   0.18 |  0.26 |    48 |
| gap>=5 held, any surprise    | ALL       |  1061 |   0.99 |  2.71 |    53 |

## LIVE rule, quarter-clustered edge vs all-event baseline, 40d

| period    |   quarters |   mean_edge |    t | pos   |
|:----------|-----------:|------------:|-----:|:------|
| 2004-2012 |         36 |        1.41 | 2.19 | 69%   |
| 2013-2019 |         28 |        0.18 | 0.33 | 57%   |
| 2020-2026 |         27 |        0.95 | 0.8  | 59%   |
| ALL       |         91 |        0.89 | 1.92 | 63%   |

LIVE-rule events per year (unseen set): {2019: 55, 2020: 46, 2021: 32, 2022: 48, 2023: 53, 2024: 73, 2025: 65, 2026: 59}
