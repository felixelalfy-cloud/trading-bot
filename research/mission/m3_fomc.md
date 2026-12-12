| sym   | period   |   fomc_days |   fomc_bp |   other_bp |   diff_t |   hit |   sum_pct_yr |
|:------|:---------|------------:|----------:|-----------:|---------:|------:|-------------:|
| SPY   | 2005-11  |          56 |      52.9 |        0.4 |     2.55 |    62 |         4.24 |
| SPY   | 2012-19  |          64 |      10.6 |        5.6 |     0.48 |    52 |         0.85 |
| SPY   | 2020-26  |          55 |      10.9 |        5.7 |     0.3  |    49 |         0.85 |
| QQQ   | 2005-11  |          56 |      58.5 |        1.4 |     2.73 |    61 |         4.68 |
| QQQ   | 2012-19  |          64 |      15.3 |        7.3 |     0.67 |    55 |         1.23 |
| QQQ   | 2020-26  |          55 |      35.2 |        6.9 |     1.22 |    60 |         2.77 |

Verdict (12 Dec 2026, worker): FAIL (decayed after publication). FOMC-day drift was huge in 2005-11 (SPY +53 bp vs +0.4 bp, t 2.55)
- inside the original paper's sample - but 2012-19 / 2020-26 only +11 bp (t 0.3-0.5) on SPY; QQQ 2020-26 +35 bp t 1.22. ~8 days/yr,
<1-3%/yr. Not worth a sleeve. fomc_dates.csv (175 dates 2005-2026) kept in the repo for later tests.
