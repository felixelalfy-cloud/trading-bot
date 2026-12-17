# ECB decision-day drift (17 Dec 2026, run M)

(ecb.europa.eu decision press releases 1999-2026, ecb_dates_fetch.py). Fixed in advance: close-to-close return on the decision day
(day 0) and the day before (day -1) vs all other days. Assets: Euro Stoxx 50 (^STOXX50E), DAX (^GDAXI), EZU (USD), EURUSD=X.
Halves 2002-13 / 2014-26 (Welch t). Pass = same sign and |t| >= 2 in both halves (and > 0.10% round-trip cost per event).

| asset     | window   | period   |   n |   mean_bp |   other_bp |   hit |     t |
|:----------|:---------|:---------|----:|----------:|-----------:|------:|------:|
| EURUSD=X  | day0     | 2002-13  | 121 |       7.8 |        0.6 |  0.5  |  0.7  |
| EURUSD=X  | day-1    | 2002-13  | 121 |       1.6 |        0.6 |  0.54 |  0.15 |
| EURUSD=X  | day0     | 2014-26  | 108 |       6.7 |       -1   |  0.53 |  1.45 |
| EURUSD=X  | day-1    | 2014-26  | 108 |       3.4 |       -1   |  0.49 |  1.15 |
| EZU       | day0     | 2002-13  | 143 |     -23.8 |        4.9 |  0.5  | -1.58 |
| EZU       | day-1    | 2002-13  | 143 |      12.9 |        4.9 |  0.56 |  0.56 |
| EZU       | day0     | 2014-26  | 108 |      -9.5 |        2.7 |  0.52 | -0.72 |
| EZU       | day-1    | 2014-26  | 108 |      25.7 |        2.7 |  0.56 |  1.51 |
| ^GDAXI    | day0     | 2002-13  | 145 |     -23.1 |        4   |  0.5  | -1.76 |
| ^GDAXI    | day-1    | 2002-13  | 145 |      15   |        4   |  0.52 |  0.84 |
| ^GDAXI    | day0     | 2014-26  | 108 |      -5.6 |        3.3 |  0.58 | -0.53 |
| ^GDAXI    | day-1    | 2014-26  | 108 |      21.8 |        3.3 |  0.58 |  1.41 |
| ^STOXX50E | day0     | 2002-13  |  81 |     -30.3 |        0.4 |  0.41 | -1.41 |
| ^STOXX50E | day-1    | 2002-13  |  81 |      14.8 |        0.4 |  0.48 |  0.82 |
| ^STOXX50E | day0     | 2014-26  | 108 |      -0.5 |        2.2 |  0.59 | -0.15 |
| ^STOXX50E | day-1    | 2014-26  | 108 |      22   |        2.2 |  0.57 |  1.6  |

Cells passing: 0

Pooled:
- EURUSD=X day-1 2002-26: n 229, 2.4 bp vs -0.3, t 0.66
- EZU day-1 2002-26: n 251, 18.4 bp vs 3.8, t 1.42
- ^GDAXI day-1 2002-26: n 253, 17.9 bp vs 3.6, t 1.53
- ^STOXX50E day-1 2002-26: n 189, 18.9 bp vs 1.6, t 1.69
