# Option D equity leg (17 Dec 2026, run M)

decade. Same frozen rule (optd_shadow.run: 50% x min(1, 15%/21d vol), rotation TLT/GLD, 10-pt band, 1.40 EUR fees on 1k) with the
equity leg swapped: SPY (S&P 500 -> e.g. Xetra SXR8/CSPX), ACWI (MSCI All-World, 2008+), 50/50 QQQ+SPY. Pre-registered: switch
only if an alternative beats QQQ by Sharpe >= +0.05 in BOTH 2005-15 and 2016-26 (ACWI: 2009-15).

| leg   | period   | start   |   cagr |   sharpe |    dd |
|:------|:---------|:--------|-------:|---------:|------:|
| QQQ   | 2005-15  | 2005-01 |    9.6 |     0.94 | -15.5 |
| QQQ   | 2016-26  | 2016-01 |    9.3 |     0.85 | -17.9 |
| QQQ   | 2022     | 2022-01 |  -15.5 |    -1.8  | -15.7 |
| SPY   | 2005-15  | 2005-01 |    8.5 |     0.87 | -14.1 |
| SPY   | 2016-26  | 2016-01 |    7.9 |     0.81 | -16   |
| SPY   | 2022     | 2022-01 |  -13   |    -1.4  | -14.7 |
| MIX   | 2005-15  | 2005-01 |    9   |     0.91 | -14.8 |
| MIX   | 2016-26  | 2016-01 |    8.8 |     0.85 | -17   |
| MIX   | 2022     | 2022-01 |  -14.7 |    -1.65 | -15.3 |
| ACWI  | 2005-15  | 2008-03 |    3.5 |     0.4  | -15.6 |
| ACWI  | 2016-26  | 2016-01 |    6.7 |     0.67 | -18.4 |
| ACWI  | 2022     | 2022-01 |  -13.4 |    -1.42 | -16   |
