# Lunar New Year windows on Asia ETFs (17 Dec 2026, run M)

Fixed in advance: CNY date from lunardate. Windows: PRE = close 6 trading days before the first US trading day on/after CNY
-> close of the last trading day before CNY (5 days); POST = close of last day before CNY -> close 5 trading days later.
ETFs EWH, EWT, EWS, EWY, FXI (EWM for breadth). Excess vs the same ETF's average 5-day return. Halves 2000-12 / 2013-26.
Pass = same sign, |t| >= 2 in both halves after 0.10% round-trip cost (t over yearly events, n ~13 each).

| sym   | window   | period   |   n |   net_excess_bp |   hit |     t |
|:------|:---------|:---------|----:|----------------:|------:|------:|
| EWH   | pre      | 2000-12  |  13 |           197.6 |  0.69 |  2.07 |
| EWH   | pre      | 2013-26  |  14 |           -49.7 |  0.5  | -0.64 |
| EWH   | post     | 2000-12  |  13 |           -85.8 |  0.46 | -1.04 |
| EWH   | post     | 2013-26  |  14 |             1.4 |  0.64 |  0.03 |
| EWT   | pre      | 2000-12  |  12 |           267   |  0.83 |  2.72 |
| EWT   | pre      | 2013-26  |  14 |           112.6 |  0.71 |  1.39 |
| EWT   | post     | 2000-12  |  12 |          -140.3 |  0.33 | -1.4  |
| EWT   | post     | 2013-26  |  14 |           -59.9 |  0.5  | -1.02 |
| EWS   | pre      | 2000-12  |  13 |            46.1 |  0.54 |  0.52 |
| EWS   | pre      | 2013-26  |  14 |            30.3 |  0.5  |  0.61 |
| EWS   | post     | 2000-12  |  13 |           -33.6 |  0.54 | -0.43 |
| EWS   | post     | 2013-26  |  14 |            34.4 |  0.57 |  0.63 |
| EWY   | pre      | 2000-12  |  12 |           322.6 |  0.83 |  2.43 |
| EWY   | pre      | 2013-26  |  14 |           117.5 |  0.57 |  1.31 |
| EWY   | post     | 2000-12  |  12 |           -59.4 |  0.58 | -0.47 |
| EWY   | post     | 2013-26  |  14 |           -35.1 |  0.5  | -0.42 |
| FXI   | pre      | 2000-12  |   8 |           120.1 |  0.62 |  0.92 |
| FXI   | pre      | 2013-26  |  14 |            52.5 |  0.64 |  0.5  |
| FXI   | post     | 2000-12  |   8 |            15.3 |  0.62 |  0.13 |
| FXI   | post     | 2013-26  |  14 |           -34.6 |  0.5  | -0.58 |
| EWM   | pre      | 2000-12  |  13 |           235.9 |  0.62 |  1.91 |
| EWM   | pre      | 2013-26  |  14 |            16.4 |  0.5  |  0.29 |
| EWM   | post     | 2000-12  |  13 |            -8.2 |  0.46 | -0.14 |
| EWM   | post     | 2013-26  |  14 |           -16.4 |  0.64 | -0.41 |

Cells passing both halves: 0


## Pooled basket (6 ETFs equal weight), PRE window

- basket PRE 2000-12: n 13, net excess 216 bp, hit 0.69, t 2.70
- basket PRE 2013-26: n 14, net excess 47 bp, hit 0.57, t 0.73
- basket PRE 2019-26: n 8, net excess 46 bp, hit 0.62, t 0.68

Yearly: 2000 483, 2001 673, 2002 306, 2003 -151, 2004 311, 2005 180, 2006 579, 2007 203, 2008 -194, 2009 -207, 2010 255, 2011 -22, 2012 394, 2013 -118, 2014 -200, 2015 60, 2016 -221, 2017 150, 2018 611, 2019 126, 2020 -346, 2021 256, 2022 -62, 2023 177, 2024 165, 2025 -48, 2026 103
