# Weekly reversal on point-in-time S&P 500 (17 Dec 2026, run M)

Every Friday close: rank members (>= 60 days data) by last-week return, raw and SECTOR-relative (minus the GICS sector mean;
sector from the Wikipedia table, removed names = own group 'NA'). Hold the bottom decile (losers) equal weight to next Friday.
Benchmark = equal weight of all members. Cost 0.10% per unit one-way turnover (losers turn over ~90%/week -> ~9%/yr drag).
Pass = NET excess t >= 2 in both 2005-14 and 2015-26. Gross shown to see if any edge exists before costs.

| period   | series    |   weeks |   ann_pct |     t |   sharpe |
|:---------|:----------|--------:|----------:|------:|---------:|
| 2005-14  | raw_gross |     520 |      21.1 |  3.78 |     1.2  |
| 2005-14  | raw_net   |     520 |      12.1 |  2.17 |     0.69 |
| 2005-14  | sec_gross |     520 |      18.8 |  3.76 |     1.19 |
| 2005-14  | sec_net   |     520 |       9.9 |  1.98 |     0.63 |
| 2015-26  | raw_gross |     625 |       5.4 |  1.41 |     0.41 |
| 2015-26  | raw_net   |     625 |      -3.6 | -0.93 |    -0.27 |
| 2015-26  | sec_gross |     625 |       5.5 |  1.78 |     0.51 |
| 2015-26  | sec_net   |     625 |      -3.5 | -1.12 |    -0.32 |

## Per year (% excess vs equal weight)

|   week |   raw_gross |   sec_gross |   sec_net |
|-------:|------------:|------------:|----------:|
|   2005 |        24.9 |        18.4 |       9.4 |
|   2006 |         4.9 |         6.6 |      -2.3 |
|   2007 |         5.7 |         6.3 |      -2.7 |
|   2008 |        46.9 |        41.7 |      33   |
|   2009 |        51.6 |        47.6 |      38.9 |
|   2010 |        27.4 |        25   |      15.8 |
|   2011 |        23.7 |        23   |      14   |
|   2012 |         6.3 |         6.6 |      -2.1 |
|   2013 |         9.8 |         8.8 |      -0.2 |
|   2014 |         9.8 |         4.4 |      -4.5 |
|   2015 |        -3.9 |        -2.4 |     -11.2 |
|   2016 |        -9.2 |        -7.8 |     -16.8 |
|   2017 |         6.9 |         8.4 |      -0.6 |
|   2018 |         6   |         9.1 |       0.1 |
|   2019 |        -3.6 |         5.5 |      -3.4 |
|   2020 |        27.1 |        23.6 |      14.6 |
|   2021 |        -0.3 |        -2.8 |     -11.9 |
|   2022 |         7.5 |         8   |      -0.9 |
|   2023 |        10.4 |         7.3 |      -1.8 |
|   2024 |         8.3 |         5   |      -4   |
|   2025 |         0.8 |         3.4 |      -5.6 |
|   2026 |        14.6 |         8.8 |       0.1 |
