# Option D vol lookback (17 Dec 2026, run M)

and EWMA (lambda 0.94). Same rule otherwise (optd_shadow.run with patched weights). Pre-registered: change only if a variant beats 21d
by Sharpe >= +0.05 in BOTH 2005-15 and 2016-26; otherwise this is a robustness check of the live choice.

| vol   | period   |   cagr |   sharpe |    dd |
|:------|:---------|-------:|---------:|------:|
| 10    | 2005-15  |    9.6 |     0.92 | -15.5 |
| 10    | 2016-26  |    9.4 |     0.86 | -17.9 |
| 21    | 2005-15  |    9.6 |     0.94 | -15.5 |
| 21    | 2016-26  |    9.3 |     0.85 | -17.9 |
| 42    | 2005-15  |    9.9 |     0.95 | -15.5 |
| 42    | 2016-26  |    8.5 |     0.79 | -19.1 |
| 63    | 2005-15  |    9.8 |     0.95 | -15.5 |
| 63    | 2016-26  |    8.8 |     0.8  | -19.3 |
| ewma  | 2005-15  |    9.5 |     0.91 | -15.5 |
| ewma  | 2016-26  |    8.8 |     0.82 | -18.5 |
