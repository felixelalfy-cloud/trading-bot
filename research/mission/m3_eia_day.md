# EIA report days: oil (Wed) and natural gas storage (Thu) (12 Dec 2026, worker) - FAIL / watch UNG Thursday

| sym   | day           | per     |   n |   day_bp |   other_bp |   diff_t |
|:------|:--------------|:--------|----:|---------:|-----------:|---------:|
| USO   | Wed (EIA oil) | 2007-16 | 518 |     12.4 |       -7.5 |     1.68 |
| USO   | Wed (EIA oil) | 2017-26 | 512 |     -1.7 |        6   |    -0.63 |
| XLE   | Wed (EIA oil) | 2007-16 | 518 |      4.9 |        3.3 |     0.17 |
| XLE   | Wed (EIA oil) | 2017-26 | 512 |     -2.3 |        7.1 |    -0.99 |
| UNG   | Thu (EIA gas) | 2007-16 | 492 |    -33.6 |       -6.4 |    -1.79 |
| UNG   | Thu (EIA gas) | 2017-26 | 503 |    -26.9 |        1.3 |    -1.71 |

UNG by weekday (bp/day):
|   Date |   2007-16 |   2017-26 |
|-------:|----------:|----------:|
|      0 |      -6.9 |      18   |
|      1 |      -6.8 |      -7.6 |
|      2 |      -1.9 |       2.6 |
|      3 |     -33.6 |     -26.9 |
|      4 |     -10   |      -6.3 |
2007-16 short-UNG-Thursday: 27.6 bp/trade, t 1.95, ann. Sharpe on active days 0.64, hit 55%
2017-26 short-UNG-Thursday: 20.9 bp/trade, t 1.44, ann. Sharpe on active days 0.46, hit 53%

Verdict: oil (USO/XLE Wednesday) flips sign -> nothing. Natural gas UNG is weakest on Thursday (gas storage report) in both periods (-34/-27 bp vs ~-6/+1, t -1.8/-1.7), the clear outlier among weekdays. But short-UNG-on-Thursday after 6 bp costs: t 1.95/1.44, Sharpe 0.64/0.46 < 0.8 -> below the pass rule. WATCH only (recheck 2027 with more data); not added.
