# PEAD strong-only for the small IBKR account (12 Dec 2026 pm, worker)

0.25%/side, w = 1/K, 346 names, 40-day hold.

| K   | entry   | period   |   cagr |   sharpe |   maxdd |    t |   beta |   alpha_yr |   alpha_t |
|:----|:--------|:---------|-------:|---------:|--------:|-----:|-------:|-----------:|----------:|
| 2   | close   | 2004-12  |   11.1 |     0.51 |   -48.5 | 1.54 |   0.87 |        8.4 |      1.17 |
| 2   | close   | 2013-19  |   21.4 |     1.07 |   -25.7 | 2.83 |   0.85 |        9   |      1.43 |
| 2   | close   | 2020-26  |   17.6 |     0.7  |   -33   | 1.85 |   0.81 |        8.5 |      0.93 |
| 2   | close   | all      |   16.1 |     0.7  |   -48.5 | 3.35 |   0.85 |        8.6 |      1.95 |
| 2   | open    | 2004-12  |   14.5 |     0.61 |   -46   | 1.84 |   0.89 |       11.4 |      1.57 |
| 2   | open    | 2013-19  |   19.8 |     1    |   -27.7 | 2.64 |   0.88 |        7.3 |      1.16 |
| 2   | open    | 2020-26  |   15.6 |     0.64 |   -32.9 | 1.69 |   0.84 |        6.4 |      0.7  |
| 2   | open    | all      |   16.4 |     0.7  |   -46   | 3.37 |   0.87 |        8.6 |      1.95 |
| 3   | close   | 2004-12  |    7.6 |     0.41 |   -49.8 | 1.24 |   0.84 |        4.8 |      0.77 |
| 3   | close   | 2013-19  |   28.2 |     1.5  |   -22.3 | 3.96 |   0.81 |       14.7 |      2.72 |
| 3   | close   | 2020-26  |   13.7 |     0.63 |   -33.1 | 1.67 |   0.8  |        4.3 |      0.58 |
| 3   | close   | all      |   15.4 |     0.73 |   -49.8 | 3.49 |   0.82 |        7.6 |      2.04 |
| 3   | open    | 2004-12  |    9.4 |     0.47 |   -46.2 | 1.42 |   0.86 |        6.4 |      1.02 |
| 3   | open    | 2013-19  |   26.6 |     1.41 |   -22   | 3.73 |   0.84 |       13.1 |      2.42 |
| 3   | open    | 2020-26  |   13.3 |     0.62 |   -33   | 1.62 |   0.83 |        3.6 |      0.49 |
| 3   | open    | all      |   15.6 |     0.73 |   -46.2 | 3.5  |   0.84 |        7.5 |      2.03 |
| SPY | hold    | 2004-12  |    4.9 |     0.33 |   -55.2 | 0.99 | nan    |      nan   |    nan    |
| SPY | hold    | 2013-19  |   14.6 |     1.13 |   -19.3 | 2.98 | nan    |      nan   |    nan    |
| SPY | hold    | 2020-26  |   13.5 |     0.73 |   -33.7 | 1.93 | nan    |      nan   |    nan    |
| SPY | hold    | all      |   10.4 |     0.62 |   -55.2 | 2.98 | nan    |      nan   |    nan    |
## Verdict: FAIL for the 1k IBKR account
- 2-3 positions, strong events only, 0.25%/side: 2004-26 CAGR 15-16% vs SPY 10.4%, Sharpe 0.70-0.73 vs 0.62, alpha t ~2.0, but max DD -46..-50%, and 2020-26 Sharpe 0.62-0.70 (SPY 0.73). Pass needs >= 0.8 in every period. Too concentrated; edge after costs ~ SPY lately. Entry at the next open is as good as at the close (Felix would not need to be online at 21:50).
