# Stock momentum / low-MAX on point-in-time S&P 500 (17 Dec 2026, run K)

Monthly at the last close: rank members (>= 260 days of data) by 12-1 month return (skip last month) and by 6-1; hold the top
decile equal weight for one month. Benchmark = equal-weight of all members (same data, same survivorship). Cost 0.10% per unit
of one-way turnover. Also the 'MAX' lottery effect: bottom decile by max daily return of the last month vs all.
Delisted inside a month: last price carried (return to delisting). Pass = excess t >= 2 and Sharpe of excess >= 0.5 in both
2005-14 and 2015-26 (alpha vs EW, monthly).

| rule    | period   |   months |   excess_pct_yr |     t |   ex_sharpe |   sharpe |   ew_sharpe |   maxdd |
|:--------|:---------|---------:|----------------:|------:|------------:|---------:|------------:|--------:|
| mom12_1 | 2005-14  |      119 |            -1.6 | -0.4  |       -0.13 |     0.63 |        0.81 |   -53.8 |
| mom12_1 | 2015-26  |      144 |             3   |  0.77 |        0.22 |     0.79 |        0.78 |   -19.7 |
| mom6_1  | 2005-14  |      119 |            -0.7 | -0.21 |       -0.07 |     0.7  |        0.81 |   -56.7 |
| mom6_1  | 2015-26  |      144 |             1.7 |  0.49 |        0.14 |     0.72 |        0.78 |   -27.8 |
| lowMAX  | 2005-14  |      119 |            -2.7 | -0.78 |       -0.25 |     0.98 |        0.81 |   -36.6 |
| lowMAX  | 2015-26  |      144 |            -5.1 | -2.27 |       -0.65 |     0.54 |        0.78 |   -22   |

Per year (%):

|   month |    ew |   mom12_1 |   mom6_1 |   lowMAX |
|--------:|------:|----------:|---------:|---------:|
|    2005 |  17.5 |      34.2 |     34.5 |      6.6 |
|    2006 |  19.3 |      17.6 |     17.9 |     18.5 |
|    2007 |   7   |      28.1 |     37.1 |      5.7 |
|    2008 | -35.2 |     -44   |    -45.8 |    -26.6 |
|    2009 |  48.5 |      12.9 |     22.4 |     25.9 |
|    2010 |  23.5 |      20.8 |      8.5 |     15.8 |
|    2011 |   2.2 |      -5.9 |     -1.9 |     21.6 |
|    2012 |  19.5 |      19.4 |     13.8 |     13.1 |
|    2013 |  37.9 |      45.3 |     54.3 |     27.6 |
|    2014 |  14.7 |      11.7 |     15.7 |     14   |
|    2015 |  -1.4 |       6.5 |      2.4 |     -5   |
|    2016 |  16.4 |       4.1 |     16.1 |     17.3 |
|    2017 |  21.2 |      20.2 |     21.9 |     22.7 |
|    2018 |  -6.6 |      -5.9 |      2.2 |    -10   |
|    2019 |  31.5 |      29.3 |     20.6 |     26.9 |
|    2020 |  14   |      22.3 |     11.5 |      5.3 |
|    2021 |  30.2 |      15.8 |     31.7 |     26.3 |
|    2022 | -12.3 |      -1.1 |    -11.8 |     -8.7 |
|    2023 |  17.5 |      12.5 |     18.1 |      4.5 |
|    2024 |  14.7 |      28.8 |     21.7 |     11.8 |
|    2025 |  14.3 |      19.4 |     11.9 |     -4.4 |
|    2026 |  12.8 |      30.6 |     17.6 |      3.7 |

Verdict: FAIL (confirms 12 Dec 'not proven'). On point-in-time members 12-1 momentum top decile vs equal weight: -1.6 %/yr (t -0.4,
2005-14) / +3.0 %/yr (t 0.8, 2015-26), drawdown -54% in 2008-09; 6-1 same picture; low-MAX loses (t -0.8 / -2.3).
Cache of 642 point-in-time S&P names (2004-26) is rebuilt by m3_taxloss.py into /tmp (not committed).
