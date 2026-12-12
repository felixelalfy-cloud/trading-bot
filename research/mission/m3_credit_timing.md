| rule             | period   |   cagr |   sharpe |   maxdd |    t |   beta |   alpha_yr |   alpha_t |   switches_yr |
|:-----------------|:---------|-------:|---------:|--------:|-----:|-------:|-----------:|----------:|--------------:|
| HYG/IEF > SMA50  | 2008-15  |   10.1 |     0.76 |   -21.9 | 2.14 |   0.24 |        7.4 |      1.62 |           4.2 |
| HYG/IEF > SMA50  | 2016-26  |   10.6 |     0.7  |   -44.6 | 2.33 |   0.44 |        2.8 |      0.74 |           4.5 |
| HYG/IEF > SMA100 | 2008-15  |   15.7 |     1.15 |   -17.3 | 3.26 |   0.2  |       12.8 |      2.87 |           2.5 |
| HYG/IEF > SMA100 | 2016-26  |   14.1 |     0.89 |   -40.5 | 2.93 |   0.46 |        5.7 |      1.49 |           2.7 |
| HYG/IEF > SMA200 | 2008-15  |   14.9 |     1.15 |   -12.6 | 3.26 |   0.15 |       12.6 |      2.91 |           1.2 |
| HYG/IEF > SMA200 | 2016-26  |   12.9 |     0.76 |   -42.9 | 2.52 |   0.59 |        2.4 |      0.66 |           2   |
| QQQ > SMA200     | 2008-15  |   11.4 |     0.76 |   -21.1 | 2.14 |   0.38 |        6.9 |      1.47 |           1.6 |
| QQQ > SMA200     | 2016-26  |   14.4 |     0.81 |   -28.6 | 2.68 |   0.67 |        2.3 |      0.68 |           1.4 |
| QQQ buy & hold   | 2008-15  |   11.3 |     0.59 |   -49.4 | 1.66 | nan    |      nan   |    nan    |         nan   |
| QQQ buy & hold   | 2016-26  |   18.1 |     0.85 |   -35.1 | 2.82 | nan    |      nan   |    nan    |         nan   |

Verdict (12 Dec 2026, worker): FAIL. Credit timing looked great in 2008-15 (SMA100/200: Sharpe 1.15, alpha t 2.9 - mostly the 2008 escape)
but 2016-26 Sharpe 0.70-0.89 with DD -40..-45% (worse than QQQ's -35%: in 2022 the IEF fallback fell too) and alpha t 0.7-1.5. Not for IBKR.
