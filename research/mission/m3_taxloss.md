# Year-end tax-loss reversal, S&P 500 point-in-time (17 Dec 2026, run K)

Rule fixed in advance: entry at the close of the last trading day <= 18 Dec; losers = bottom decile of the point-in-time S&P 500
by return from the last close of the previous year to entry (needs >= 200 days of data); exit at the close of the 10th trading
day of January. Measure: equal-weight loser basket minus equal-weight all members (same window), after 0.10% round trip.
Also winners decile and the loser-minus-winner spread. Point-in-time membership = Dec 2025 Wikipedia list with later adds
removed and later removals put back (sp500_changes_wiki.csv); names with no Yahoo data (mostly acquired) are missing ->
some survivorship left (bankrupt losers missing biases losers UP). Pass = t >= 2 in both 2005-14 and 2015-25 (one obs per year
-> use per-stock clustered by year? no: one basket return per year, t over years; so need a big effect).

| stat                          | period   |   years |   mean_pct |   hit |     t |
|:------------------------------|:---------|--------:|-----------:|------:|------:|
| losers - all (after cost)     | 2005-14  |      10 |       0.63 |    50 |  0.57 |
| losers - winners (after cost) | 2005-14  |      10 |      -0.16 |    40 | -0.1  |
| losers - all (after cost)     | 2015-25  |      11 |       1.26 |    64 |  1.41 |
| losers - winners (after cost) | 2015-25  |      11 |      -0.12 |    64 | -0.08 |
| losers - all (after cost)     | all      |      21 |       0.96 |    57 |  1.4  |
| losers - winners (after cost) | all      |      21 |      -0.14 |    52 | -0.13 |

Per year (% over ~3.5 weeks):

|   year |   n |    ew |   losers |   winners |   los_x |   lmw |   los_ytd |
|-------:|----:|------:|---------:|----------:|--------:|------:|----------:|
|   2005 | 319 |  1.93 |     0.79 |      7.01 |   -1.24 | -6.42 |    -20.02 |
|   2006 | 323 |  1.56 |    -0.88 |      3.7  |   -2.54 | -4.77 |    -14.67 |
|   2007 | 330 | -6.07 |    -8.19 |     -5.41 |   -2.22 | -2.97 |    -44.46 |
|   2008 | 334 | -3.48 |    -2.24 |     -5.21 |    1.14 |  2.77 |    -73.61 |
|   2009 | 344 |  3.57 |     4.81 |      4.79 |    1.14 | -0.18 |    -16.13 |
|   2010 | 347 |  3.96 |     6.67 |      2.67 |    2.61 |  3.81 |    -16.39 |
|   2011 | 356 |  7.64 |    16.5  |      4.66 |    8.77 | 11.64 |    -42.81 |
|   2012 | 370 |  2.87 |     2.48 |      4.63 |   -0.49 | -2.35 |    -16.63 |
|   2013 | 378 |  2.64 |     4.73 |      3.25 |    2    |  1.28 |     -9.06 |
|   2014 | 388 | -3.03 |    -5.81 |     -1.56 |   -2.87 | -4.45 |    -22.04 |
|   2015 | 401 | -6.77 |   -11.39 |     -6.33 |   -4.72 | -5.26 |    -45.17 |
|   2016 | 422 |  0.76 |     3.34 |      0.53 |    2.48 |  2.61 |    -20.29 |
|   2017 | 436 |  2.86 |     5.84 |      5.04 |    2.89 |  0.61 |    -20.43 |
|   2018 | 447 |  3.32 |     5.52 |      4.54 |    2.1  |  0.78 |    -40.77 |
|   2019 | 458 |  2.56 |     4.79 |      3.53 |    2.13 |  1.06 |    -11.62 |
|   2020 | 464 |  3.6  |     7.8  |      3.58 |    4.1  |  4.02 |    -35.16 |
|   2021 | 471 |  2.67 |     4.31 |      3.7  |    1.53 |  0.4  |    -16.39 |
|   2022 | 478 |  5.67 |    11.77 |      1.62 |    6    |  9.95 |    -51.5  |
|   2023 | 485 | -0.31 |    -0.64 |      0.35 |   -0.43 | -1.19 |    -23.98 |
|   2024 | 488 |  2.95 |     2.64 |      7.33 |   -0.41 | -4.88 |    -31.16 |
|   2025 | 497 |  4.41 |     2.65 |     11.91 |   -1.86 | -9.46 |    -29.29 |

Verdict: FAIL. Losers minus all +0.63% (t 0.57, 2005-14) / +1.26% (t 1.41, 2015-25); losers minus winners ~0 (t -0.1 both).
Members per year only ~320-500 (Wikipedia change table incomplete before ~2010) and ~200 removed names lack Yahoo data.
The loser 'bounce' is mostly beta (big in rebound Januaries 2011/2022, negative in 2007/2014/2015). Closed.
