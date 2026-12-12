# M3 small-account check (1,000 EUR, 1.25 EUR/ticket + 0.05% spread)

alpha = yearly return not explained by QQQ beta; alpha_t = its t-stat.

| name                 |   cagr |   sharpe |   maxdd |    t | period   |   tickets_yr |   beta |   alpha_pct |   alpha_t |
|:---------------------|-------:|---------:|--------:|-----:|:---------|-------------:|-------:|------------:|----------:|
| A QQQ>SMA6           |    9.7 |     0.7  |   -21.9 | 2.31 | TRAIN    |          4   |   0.49 |         4.3 |      1.32 |
| A QQQ>SMA6           |   13.6 |     0.8  |   -28.6 | 2.64 | TEST     |          3.5 |   0.64 |         2.1 |      0.64 |
| D volmanaged         |    8.7 |     0.63 |   -32.2 | 2.09 | TRAIN    |         16.9 |   0.66 |         1.3 |      0.74 |
| D volmanaged         |   12.1 |     0.8  |   -24.8 | 2.64 | TEST     |         18.6 |   0.67 |        -0.1 |     -0.07 |
| D volmanaged band20% |    9.5 |     0.71 |   -32.5 | 2.35 | TRAIN    |          3.3 |   0.63 |         2.3 |      1.47 |
| D volmanaged band20% |   14   |     0.9  |   -21.7 | 2.98 | TEST     |          7.1 |   0.67 |         1.6 |      0.96 |
| B dualmom3           |   12.5 |     0.75 |   -29.7 | 2.49 | TRAIN    |          9.1 |   0.16 |        11.4 |      2.16 |
| B dualmom3           |    9.8 |     0.6  |   -19.5 | 1.98 | TEST     |         10.1 |   0.31 |         5.2 |      1    |
| C top2 3m            |    6.9 |     0.57 |   -21.4 | 1.87 | TRAIN    |         17.3 |   0.17 |         5.4 |      1.39 |
| C top2 3m            |    7.6 |     0.61 |   -18.3 | 2    | TEST     |         16.7 |   0.29 |         2.7 |      0.74 |
| QQQ B&H              |   10.7 |     0.59 |   -53.4 | 1.95 | TRAIN    |              |        |             |           |
| QQQ B&H              |   18.1 |     0.85 |   -35.1 | 2.82 | TEST     |              |        |             |           |
