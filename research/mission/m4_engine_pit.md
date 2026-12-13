# Paper engine with vs without PEAD (13 Dec 2026, run G)

PEAD here uses the current-member event sample (survivorship up). Point-in-time it is ~0/trade since 2020 (pead_removed.md), so read 'without PEAD' as the honest base and PEAD as a lottery ticket on paper.

| what                       | period   |   cagr |   sharpe |   maxdd |    t |   beta |   alpha_yr |   alpha_t |
|:---------------------------|:---------|-------:|---------:|--------:|-----:|-------:|-----------:|----------:|
| engine (live, biased PEAD) | 2005-12  |   27.6 |     1.17 |   -22.5 | 3.19 |   0.68 |       19.7 |      3.15 |
| engine without PEAD        | 2005-12  |   23   |     1.34 |   -17.9 | 3.66 |   0.32 |       18.5 |      3.44 |
| PEAD sleeve alone (biased) | 2005-12  |    4.5 |     0.44 |   -19.7 | 1.21 |   0.35 |        1.1 |      0.39 |
| QQQ                        | 2005-12  |    8.6 |     0.47 |   -53.4 | 1.29 |   1    |        0   |      1.77 |
| engine (live, biased PEAD) | 2013-19  |   27.5 |     1.67 |   -19.5 | 4.41 |   0.66 |       12.8 |      3.06 |
| engine without PEAD        | 2013-19  |   15.7 |     1.34 |   -15.6 | 3.53 |   0.38 |        7.8 |      2.15 |
| PEAD sleeve alone (biased) | 2013-19  |   10.5 |     1.48 |    -6.4 | 3.91 |   0.27 |        5   |      2.45 |
| QQQ                        | 2013-19  |   19.7 |     1.2  |   -22.8 | 3.17 |   1    |        0   |      1.54 |
| engine (live, biased PEAD) | 2020-26  |   45.7 |     1.53 |   -23.9 | 4.03 |   0.78 |       25.9 |      3.7  |
| engine without PEAD        | 2020-26  |   37.2 |     1.6  |   -21.9 | 4.21 |   0.49 |       24.3 |      3.7  |
| PEAD sleeve alone (biased) | 2020-26  |    7   |     0.68 |   -18.6 | 1.8  |   0.29 |        1.7 |      0.55 |
| QQQ                        | 2020-26  |   17.9 |     0.78 |   -35.1 | 2.06 |   1    |       -0   |     -1.8  |

Monthly 2005-26 without PEAD: p10 -2.3%, median 1.5%, p90 6.3%, months > 0: 72%
