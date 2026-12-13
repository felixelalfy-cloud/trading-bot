# PEAD on 394 S&P 400 MID-CAP stocks (current members, survivorship bias UP) (28748 events, 2003-01-09..2026-12-09)

Excess vs SPY per trade in %, after 0.10% round trip. Rule fixed in advance (same as the live paper rule).

## hold 20d

| rule                         | period    |     n |   mean |    t |   win |
|:-----------------------------|:----------|------:|-------:|-----:|------:|
| ALL events (baseline)        | 2004-2012 |  8692 |   0.22 | 2.13 |    49 |
| ALL events (baseline)        | 2013-2019 |  8816 |   0.29 | 3.61 |    50 |
| ALL events (baseline)        | 2020-2026 | 10470 |   0.27 | 2.81 |    49 |
| ALL events (baseline)        | ALL       | 27978 |   0.26 | 4.8  |    49 |
| gap>=3 held surprise>0       | 2004-2012 |   803 |   0.56 | 1.65 |    51 |
| gap>=3 held surprise>0       | 2013-2019 |   784 |   0.96 | 3.18 |    54 |
| gap>=3 held surprise>0       | 2020-2026 |  1148 |   0.48 | 1.47 |    50 |
| gap>=3 held surprise>0       | ALL       |  2735 |   0.64 | 3.37 |    52 |
| LIVE: gap>=5 held surprise>0 | 2004-2012 |   458 |   0.45 | 0.91 |    49 |
| LIVE: gap>=5 held surprise>0 | 2013-2019 |   426 |   0.99 | 2.08 |    51 |
| LIVE: gap>=5 held surprise>0 | 2020-2026 |   703 |   0.36 | 0.78 |    49 |
| LIVE: gap>=5 held surprise>0 | ALL       |  1587 |   0.56 | 1.97 |    50 |
| gap>=5 held, any surprise    | 2004-2012 |   491 |   0.34 | 0.7  |    49 |
| gap>=5 held, any surprise    | 2013-2019 |   454 |   0.87 | 1.78 |    50 |
| gap>=5 held, any surprise    | 2020-2026 |   751 |   0.29 | 0.65 |    49 |
| gap>=5 held, any surprise    | ALL       |  1696 |   0.46 | 1.66 |    49 |

## hold 40d

| rule                         | period    |     n |   mean |     t |   win |
|:-----------------------------|:----------|------:|-------:|------:|------:|
| ALL events (baseline)        | 2004-2012 |  8692 |   1.22 |  7.45 |    52 |
| ALL events (baseline)        | 2013-2019 |  8816 |   0.35 |  3.09 |    49 |
| ALL events (baseline)        | 2020-2026 | 10130 |  -0.46 | -3.15 |    44 |
| ALL events (baseline)        | ALL       | 27638 |   0.33 |  3.98 |    48 |
| gap>=3 held surprise>0       | 2004-2012 |   803 |   2.06 |  3.97 |    54 |
| gap>=3 held surprise>0       | 2013-2019 |   784 |   1.33 |  3.3  |    53 |
| gap>=3 held surprise>0       | 2020-2026 |  1111 |  -0.12 | -0.28 |    46 |
| gap>=3 held surprise>0       | ALL       |  2698 |   0.95 |  3.55 |    50 |
| LIVE: gap>=5 held surprise>0 | 2004-2012 |   458 |   1.72 |  2.28 |    49 |
| LIVE: gap>=5 held surprise>0 | 2013-2019 |   426 |   1.2  |  1.87 |    50 |
| LIVE: gap>=5 held surprise>0 | 2020-2026 |   680 |  -0.04 | -0.07 |    45 |
| LIVE: gap>=5 held surprise>0 | ALL       |  1564 |   0.81 |  2.08 |    47 |
| gap>=5 held, any surprise    | 2004-2012 |   491 |   1.55 |  2.14 |    48 |
| gap>=5 held, any surprise    | 2013-2019 |   454 |   1.26 |  1.88 |    49 |
| gap>=5 held, any surprise    | 2020-2026 |   725 |  -0.42 | -0.7  |    44 |
| gap>=5 held, any surprise    | ALL       |  1670 |   0.61 |  1.61 |    47 |

## LIVE rule, quarter-clustered edge vs all-event baseline, 40d

| period    |   quarters |   mean_edge |    t | pos   |
|:----------|-----------:|------------:|-----:|:------|
| 2004-2012 |         36 |        0.36 | 0.62 | 56%   |
| 2013-2019 |         28 |        0.98 | 1.37 | 57%   |
| 2020-2026 |         27 |        0.62 | 0.88 | 59%   |
| ALL       |         91 |        0.63 | 1.66 | 57%   |

LIVE-rule events per year (unseen set): {2019: 84, 2020: 88, 2021: 52, 2022: 83, 2023: 105, 2024: 140, 2025: 125, 2026: 116}
