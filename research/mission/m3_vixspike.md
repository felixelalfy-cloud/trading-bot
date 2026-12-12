| name               | period   |   cagr |   sharpe |   maxdd |    t |
|:-------------------|:---------|-------:|---------:|--------:|-----:|
| spike sleeve alone | 2006-15  |    2.4 |     0.26 |   -29   | 0.82 |
| spike sleeve alone | 2016-26  |    3.2 |     0.3  |   -23.9 | 1    |
| core               | 2006-15  |   14.7 |     1.01 |   -19   | 3.19 |
| core               | 2016-26  |   27.5 |     1.44 |   -20.2 | 4.76 |
| core + 0.33 spike  | 2006-15  |   15.5 |     0.97 |   -21.1 | 3.06 |
| core + 0.33 spike  | 2016-26  |   28.7 |     1.35 |   -20.8 | 4.46 |
| core + 0.5 spike   | 2006-15  |   15.7 |     0.94 |   -23.4 | 2.96 |
| core + 0.5 spike   | 2016-26  |   28.6 |     1.29 |   -21.1 | 4.27 |

spike time in market: 14%; corr spike sleeve vs core: 0.38

Verdict (12 Dec 2026, worker): FAIL. VIX spike -> buy QQQ 5 days: alone Sharpe 0.26 / 0.30; next to the core it lowers Sharpe
(1.01 -> 0.94-0.97, 1.44 -> 1.29-1.35). MRD already harvests panic days with better timing (IBS).
