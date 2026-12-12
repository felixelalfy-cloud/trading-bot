| rule   | period   |   cagr |   sharpe |   maxdd |    t |
|:-------|:---------|-------:|---------:|--------:|-----:|
| live   | 2005-15  |    7.6 |     0.65 |   -15.8 | 2.14 |
| live   | 2016-26  |   23.3 |     1.36 |   -19.3 | 4.48 |
| V1     | 2005-15  |    7.2 |     0.56 |   -16.1 | 1.86 |
| V1     | 2016-26  |   24.7 |     1.39 |   -19.9 | 4.58 |
| V2     | 2005-15  |    5.6 |     0.47 |   -18.2 | 1.57 |
| V2     | 2016-26  |   21.8 |     1.32 |   -14.8 | 4.36 |
| V3     | 2005-15  |    6   |     0.55 |   -17.9 | 1.83 |
| V3     | 2016-26  |   20.4 |     1.29 |   -16.4 | 4.26 |

Sharpe minus live:
| rule   |   2005-15 |   2016-26 |
|:-------|----------:|----------:|
| V1     |     -0.09 |      0.03 |
| V2     |     -0.18 |     -0.04 |
| V3     |     -0.1  |     -0.07 |
| live   |      0    |      0    |

Verdict (12 Dec 2026, worker): keep live. Dropping or flipping the SMA200 condition on the RSI2 path never helps in both periods
(V1 -0.09/+0.03, V2 -0.18/-0.04, IBS-only -0.10/-0.07). The SMA200 gate on the RSI path is useful even though below-SMA200 IBS dips are the best trades.
