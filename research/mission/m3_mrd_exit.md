| exit   | period   |   expo |   cagr |   sharpe |    t |    dd |
|:-------|:---------|-------:|-------:|---------:|-----:|------:|
| live   | 2005-15  |     34 |    7.6 |     0.65 | 2.14 | -15.8 |
| live   | 2016-26  |     32 |   23.3 |     1.36 | 4.48 | -19.3 |
| A      | 2005-15  |     52 |   12.5 |     0.8  | 2.64 | -16.2 |
| A      | 2016-26  |     49 |   21.1 |     1.07 | 3.55 | -21.7 |
| B      | 2005-15  |     52 |   12   |     0.76 | 2.53 | -18.6 |
| B      | 2016-26  |     49 |   21   |     1.03 | 3.39 | -23.8 |
| C      | 2005-15  |     46 |   10.5 |     0.71 | 2.36 | -16.4 |
| C      | 2016-26  |     43 |   20   |     1.03 | 3.41 | -20   |
| D      | 2005-15  |     52 |    9.6 |     0.68 | 2.24 | -25   |
| D      | 2016-26  |     50 |   23.2 |     1.17 | 3.87 | -20.5 |
| E      | 2005-15  |     62 |    8.9 |     0.58 | 1.94 | -38.3 |
| E      | 2016-26  |     61 |   24.3 |     1.13 | 3.75 | -21.5 |

Sharpe vs live:
| exit   |   2005-15 |   2016-26 |
|:-------|----------:|----------:|
| A      |      0.15 |     -0.29 |
| B      |      0.11 |     -0.33 |
| C      |      0.06 |     -0.33 |
| D      |      0.03 |     -0.19 |
| E      |     -0.07 |     -0.23 |
| live   |      0    |      0    |

Variants beating live by >= 0.05 in BOTH periods: none -> keep live exit

Verdict (12 Dec 2026, worker): keep live exit (rule set in advance). Note: longer exits (A: close > yesterday's high) look better on the
unseen 2005-15 (Sharpe 0.65 -> 0.80, CAGR 7.6 -> 12.5%) but clearly worse in 2016-26 (1.36 -> 1.07). 2016-26 is the fit period of the
live exit, so this is mildly in A's favour; not enough to switch. Re-check after the paper forward test.
