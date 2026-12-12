# PEAD exit rules vs live 40-day hold (12 Dec 2026 pm, worker)

L live 40d; A stop below reaction-day open; B stop below pre-earnings close; C take profit +15%. Sleeve on the whole account.

| exit   | period   |   cagr |   sharpe |   maxdd |    t |   beta |   alpha_yr |   alpha_t |
|:-------|:---------|-------:|---------:|--------:|-----:|-------:|-----------:|----------:|
| L      | 2004-12  |    5.8 |     0.57 |   -19.7 | 1.71 |   0.38 |        3.6 |      1.43 |
| L      | 2013-19  |   10.5 |     1.48 |    -6.4 | 3.91 |   0.35 |        5.2 |      2.59 |
| L      | 2020-26  |    7   |     0.68 |   -18.6 | 1.8  |   0.37 |        1.9 |      0.63 |
| A      | 2004-12  |    2.1 |     0.3  |   -15.5 | 0.9  |   0.19 |        1.1 |      0.46 |
| A      | 2013-19  |    9.8 |     1.61 |    -5.8 | 4.25 |   0.24 |        6.1 |      3.15 |
| A      | 2020-26  |    5.8 |     0.79 |   -14.1 | 2.08 |   0.18 |        3.4 |      1.33 |
| B      | 2004-12  |    4.8 |     0.53 |   -12.4 | 1.58 |   0.3  |        3.1 |      1.23 |
| B      | 2013-19  |    9.1 |     1.34 |    -8.5 | 3.54 |   0.33 |        4.1 |      2.12 |
| B      | 2020-26  |    9.3 |     1.03 |   -14.4 | 2.72 |   0.28 |        5.2 |      1.94 |
| C      | 2004-12  |    7.2 |     0.7  |   -16.9 | 2.1  |   0.37 |        4.9 |      2.01 |
| C      | 2013-19  |    8.5 |     1.27 |    -8.5 | 3.35 |   0.35 |        3.3 |      1.79 |
| C      | 2020-26  |    7.8 |     0.75 |   -19.7 | 1.98 |   0.38 |        2.5 |      0.86 |
## Verdict: keep the live 40-day hold
- No exit improves Sharpe AND return in all 3 periods (A: worse 2004-12; B: worse 2004-19; C: worse 2013-19).
- Current paper PEAD (pead + peadw, tilt) as a sleeve on the whole account: Sharpe 0.57 / 1.48 / 0.68, alpha 3.6 / 5.2 / 1.9 %/yr (t 1.4 / 2.6 / 0.6).
