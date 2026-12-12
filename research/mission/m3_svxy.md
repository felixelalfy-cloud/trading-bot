| name                     | period                  |   cagr |   sharpe |   maxdd |    t |
|:-------------------------|:------------------------|-------:|---------:|--------:|-----:|
| SVXY buy&hold            | 2012-18 (-1x era)       |    7.1 |     0.58 |   -93.1 | 1.52 |
| SVXY buy&hold            | 2019-26 (-0.5x, unseen) |   11.2 |     0.48 |   -62.2 | 1.34 |
| SVXY contango only       | 2012-18 (-1x era)       |   37.5 |     0.9  |   -45.4 | 2.37 |
| SVXY contango only       | 2019-26 (-0.5x, unseen) |    0.6 |     0.17 |   -39.1 | 0.47 |
| core MRD+0.5ROT          | 2012-18 (-1x era)       |    8.5 |     0.81 |   -17.3 | 2.14 |
| core MRD+0.5ROT          | 2019-26 (-0.5x, unseen) |   32   |     1.5  |   -20.2 | 4.22 |
| core + 0.1 SVXY-contango | 2012-18 (-1x era)       |   13.2 |     1.04 |   -16.3 | 2.74 |
| core + 0.1 SVXY-contango | 2019-26 (-0.5x, unseen) |   32.4 |     1.46 |   -21.7 | 4.11 |
| core + 0.2 SVXY-contango | 2012-18 (-1x era)       |   17.8 |     1.1  |   -18.7 | 2.91 |
| core + 0.2 SVXY-contango | 2019-26 (-0.5x, unseen) |   32.7 |     1.4  |   -23.4 | 3.95 |

SVXY contango per year %:
|    |   2012 |   2013 |   2014 |   2015 |   2016 |   2017 |   2018 |   2019 |   2020 |   2021 |   2022 |   2023 |   2024 |   2025 |   2026 |
|---:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
|  0 |    175 |     34 |     -4 |    -14 |     77 |    138 |    -27 |      5 |      2 |     17 |    -23 |     50 |    -10 |     22 |    -33 |

corr SVXY-contango vs core (2019-26): 0.23; time in: 79%

Verdict (12 Dec 2026, worker): FAIL. In the unseen -0.5x era (2019-26) the contango filter gives Sharpe 0.17, t 0.47 (buy & hold 0.48);
as a sleeve it LOWERS the core's Sharpe (1.50 -> 1.46 / 1.40) and deepens DD. The 2012-18 result was the -1x era + 2012/2017 bull. Not added.
