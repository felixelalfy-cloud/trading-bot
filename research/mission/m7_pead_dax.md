# PEAD on German large caps for IBKR (12 Dec 2026 pm, worker)

63 names, 21 with events, 31 events. x40 after 0.5% round trip.

## Event edge vs DAX (minus any-day baseline)

| period   | events   |   n |   names |   edge |   baseline |     t |
|:---------|:---------|----:|--------:|-------:|-----------:|------:|
| 2014-19  | all      |  12 |       9 |  -3.31 |       0.81 | -1.1  |
| 2014-19  | strong   |   7 |       5 |  -5.19 |       0.81 | -1.03 |
| 2014-19  | weak     |   5 |       5 |  -0.67 |       0.81 | -0.37 |
| 2020-26  | all      |  18 |      15 |  -3.45 |      -0.02 | -1.65 |
| 2020-26  | strong   |  14 |      12 |  -4.64 |      -0.02 | -2.13 |
| 2020-26  | weak     |   4 |       4 |   0.71 |      -0.02 |  0.12 |
| all      | all      |  30 |      20 |  -3.43 |       0.35 | -2.01 |
| all      | strong   |  21 |      15 |  -4.92 |       0.35 | -2.3  |
| all      | weak     |   9 |       7 |   0.03 |       0.35 |  0.01 |

## Portfolio (whole account, 0.25%/side)

| events      |   K | entry   | period   |   cagr |   sharpe |   maxdd |     t |   beta |   alpha_yr |   alpha_t |
|:------------|----:|:--------|:---------|-------:|---------:|--------:|------:|-------:|-----------:|----------:|
| all events  |   2 | close   | 2014-19  |   -2.2 |    -0.09 |   -36   | -0.23 |   0.18 |       -2.5 |     -0.47 |
| all events  |   2 | close   | 2020-26  |   -0.3 |     0.03 |   -25.5 |  0.09 |   0.18 |       -1.6 |     -0.38 |
| all events  |   2 | open    | 2014-19  |   -2.6 |    -0.12 |   -37.7 | -0.3  |   0.18 |       -2.9 |     -0.53 |
| all events  |   2 | open    | 2020-26  |   -0.5 |     0.02 |   -28.1 |  0.05 |   0.18 |       -1.8 |     -0.42 |
| all events  |   3 | close   | 2014-19  |   -1.3 |    -0.09 |   -25   | -0.23 |   0.12 |       -1.7 |     -0.47 |
| all events  |   3 | close   | 2020-26  |   -0.1 |     0.03 |   -17.3 |  0.09 |   0.12 |       -1.1 |     -0.38 |
| all events  |   3 | open    | 2014-19  |   -1.5 |    -0.12 |   -26.3 | -0.3  |   0.12 |       -1.9 |     -0.53 |
| all events  |   3 | open    | 2020-26  |   -0.2 |     0.02 |   -19.5 |  0.05 |   0.12 |       -1.2 |     -0.42 |
| strong only |   2 | close   | 2014-19  |   -1.7 |    -0.08 |   -31.8 | -0.19 |   0.13 |       -1.8 |     -0.39 |
| strong only |   2 | close   | 2020-26  |   -0.5 |     0    |   -21.3 |  0.01 |   0.14 |       -1.6 |     -0.4  |
| strong only |   2 | open    | 2014-19  |   -2.1 |    -0.11 |   -32   | -0.28 |   0.13 |       -2.3 |     -0.48 |
| strong only |   2 | open    | 2020-26  |   -0.9 |    -0.03 |   -20.9 | -0.09 |   0.15 |       -2   |     -0.51 |
| strong only |   3 | close   | 2014-19  |   -0.9 |    -0.08 |   -21.9 | -0.19 |   0.09 |       -1.2 |     -0.39 |
| strong only |   3 | close   | 2020-26  |   -0.2 |     0    |   -14.6 |  0.01 |   0.1  |       -1   |     -0.4  |
| strong only |   3 | open    | 2014-19  |   -1.2 |    -0.11 |   -22.1 | -0.28 |   0.09 |       -1.5 |     -0.48 |
| strong only |   3 | open    | 2020-26  |   -0.5 |    -0.03 |   -14.3 | -0.09 |   0.1  |       -1.3 |     -0.51 |
| DAX hold    | nan | nan     | 2014-19  |    5.6 |     0.4  |   -29.3 |  0.98 | nan    |      nan   |    nan    |
| DAX hold    | nan | nan     | 2020-26  |    9.7 |     0.56 |   -38.8 |  1.5  | nan    |      nan   |    nan    |
## Verdict: FAIL for IBKR (and few events)
- Only 31 qualifying events on 21 of 63 German names since 2014 (gaps >= 5% that hold are rare; yfinance coverage partial). Edge vs DAX after baseline -3.4% per trade (t -2.0); strong -4.9% (t -2.3). Portfolio ~0%/yr. PEAD stays a US large-cap effect. Caveat: yfinance release times for .DE may be off by a day.
