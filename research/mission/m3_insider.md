# Insider open-market purchases (SEC Form 4) on large caps (12 Dec 2026, worker) - FAIL (faded)

Universe 346 PEAD names + 79 unseen large caps; officer/director buys >= 50k USD summed per filing day; entry next close after filing; excess vs SPY; t clustered by month.

|   hold | group                      | per     |    n |   months |   mean_pct |   med_pct |   hit |   t_month |
|-------:|:---------------------------|:--------|-----:|---------:|-----------:|----------:|------:|----------:|
|     20 | all                        | 2006-15 | 2604 |      120 |       0.79 |      0.26 |    52 |      1.95 |
|     20 | all                        | 2016-26 | 2728 |      123 |       0.14 |     -0.08 |    49 |      0.73 |
|     20 | cluster (>=2 insiders/30d) | 2006-15 |  828 |      111 |       1.04 |      0.07 |    50 |      1.39 |
|     20 | cluster (>=2 insiders/30d) | 2016-26 |  791 |      116 |       0.21 |      0.14 |    51 |      0.13 |
|     20 | CEO/CFO buy                | 2006-15 |  395 |      103 |       1.72 |     -0    |    50 |      1.37 |
|     20 | CEO/CFO buy                | 2016-26 |  537 |      115 |      -0.27 |     -0.14 |    49 |     -0.28 |
|     20 | value >= 500k              | 2006-15 |  755 |      117 |       0.78 |     -0.13 |    49 |      1.04 |
|     20 | value >= 500k              | 2016-26 | 1057 |      118 |       0.15 |      0.13 |    51 |      1.47 |
|     60 | all                        | 2006-15 | 2604 |      120 |       3.39 |      1.77 |    57 |      4.9  |
|     60 | all                        | 2016-26 | 2728 |      123 |       0.85 |      0.32 |    51 |      1.33 |
|     60 | cluster (>=2 insiders/30d) | 2006-15 |  828 |      111 |       6.35 |      3.3  |    61 |      4.22 |
|     60 | cluster (>=2 insiders/30d) | 2016-26 |  791 |      116 |       1.03 |      0.76 |    52 |     -0.4  |
|     60 | CEO/CFO buy                | 2006-15 |  395 |      103 |       6.84 |      2.36 |    59 |      3.66 |
|     60 | CEO/CFO buy                | 2016-26 |  537 |      115 |       1.5  |      0.43 |    51 |      1.12 |
|     60 | value >= 500k              | 2006-15 |  755 |      117 |       3.72 |      1.7  |    59 |      2.83 |
|     60 | value >= 500k              | 2016-26 | 1057 |      118 |       0.66 |      0.09 |    50 |      1.85 |

Verdict: strong in 2006-15 (60d +3.4%, t 4.9; clusters +6.4%, CEO/CFO +6.8%), heavily from 2008-09 bottom buying; 2016-26 only +0.85% (t 1.33), clusters t -0.4, CEO/CFO t 1.1. Edge faded after the period it was published/popular -> FAIL for large caps. Data source (SEC insider data sets, quarterly zips 2006q1-2026q1) works; insider_fetch.py rebuilds it.
