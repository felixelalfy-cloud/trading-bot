# PEAD sleeve SPY-hedged next to the core (12 Dec 2026 pm, worker)

| what               | period   |   cagr |   sharpe |   maxdd |    t |   beta |   alpha_yr |   alpha_t |
|:-------------------|:---------|-------:|---------:|--------:|-----:|-------:|-----------:|----------:|
| core               | 2005-12  |   18.5 |     1.16 |   -19   | 3.16 |   0.31 |       14.8 |      2.89 |
| core + PEAD        | 2005-12  |   23   |     1.03 |   -22.2 | 2.82 |   0.66 |       15.9 |      2.66 |
| core + PEAD hedged | 2005-12  |   21.5 |     1.19 |   -19.6 | 3.26 |   0.36 |       17   |      3.01 |
| PEAD hedged alone  | 2005-12  |    2.6 |     0.43 |    -8.3 | 1.18 |   0.05 |        2.2 |      0.96 |
| core               | 2013-19  |   11.1 |     1.02 |   -17.3 | 2.69 |   0.37 |        4.1 |      1.16 |
| core + PEAD        | 2013-19  |   22.5 |     1.44 |   -20.5 | 3.8  |   0.64 |        9.1 |      2.22 |
| core + PEAD hedged | 2013-19  |   17.8 |     1.39 |   -17.5 | 3.67 |   0.42 |        9.1 |      2.31 |
| PEAD hedged alone  | 2013-19  |    6.1 |     1.27 |    -6.2 | 3.37 |   0.05 |        5   |      2.82 |
| core               | 2020-26  |   34.3 |     1.52 |   -20.2 | 4.01 |   0.49 |       22   |      3.47 |
| core + PEAD        | 2020-26  |   42.6 |     1.47 |   -25.1 | 3.88 |   0.78 |       23.7 |      3.5  |
| core + PEAD hedged | 2020-26  |   39.2 |     1.61 |   -21.6 | 4.25 |   0.53 |       25.1 |      3.77 |
| PEAD hedged alone  | 2020-26  |    3.8 |     0.61 |    -8.8 | 1.61 |   0.04 |        3.1 |      1.3  |

Average PEAD gross exposure: 33% of the account
## Verdict: NOT changed (rule fixed in advance: better than the current engine in all 3 periods)
- Hedged vs current engine Sharpe: 1.19 vs 1.03, 1.39 vs 1.44, 1.61 vs 1.47 -> fails 2013-19 by 0.05. Max DD better (-19.6/-17.5/-21.6 vs -22.2/-20.5/-25.1), return lower (-1.5..-4.7 pts).
- Note: unhedged PEAD lowers the core's Sharpe in 2 of 3 periods (adds beta 0.3); hedged PEAD beats the core alone in all 3. Open path: revisit with forward data (needs shorting SPY on paper, ~33% of the account on average).
