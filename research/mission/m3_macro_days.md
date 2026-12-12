# CPI and jobs-report days with exact release dates (12 Dec 2026, worker) - FAIL

Dates: ALFRED vintages (macro_release_dates.py -> macro_release_dates.csv: 321 CPI, 319 jobs releases 2000-2026).

| event           | sym   | per   |   n |   ev_bp |   other_bp |   diff_t |   hit |
|:----------------|:------|:------|----:|--------:|-----------:|---------:|------:|
| CPI day         | SPY   | 01-13 | 155 |     5.7 |        2.5 |     0.3  |    56 |
| CPI day         | SPY   | 14-26 | 155 |     4.9 |        5.4 |    -0.05 |    57 |
| CPI day         | QQQ   | 01-13 | 155 |    14.7 |        2.4 |     0.95 |    55 |
| CPI day         | QQQ   | 14-26 | 155 |    17.9 |        6.8 |     0.95 |    62 |
| CPI day         | TLT   | 01-13 | 136 |    10   |        2.5 |     0.91 |    54 |
| CPI day         | TLT   | 14-26 | 155 |     2.2 |        0.8 |     0.17 |    56 |
| CPI day         | IEF   | 01-13 | 136 |     8.4 |        2   |     1.34 |    51 |
| CPI day         | IEF   | 14-26 | 155 |     2.1 |        0.7 |     0.35 |    54 |
| day before CPI  | SPY   | 01-13 | 155 |   -13.5 |        3.5 |    -1.42 |    53 |
| day before CPI  | SPY   | 14-26 | 155 |    22.2 |        4.5 |     1.69 |    55 |
| day before CPI  | QQQ   | 01-13 | 155 |   -26.7 |        4.5 |    -1.96 |    50 |
| day before CPI  | QQQ   | 14-26 | 155 |    29.9 |        6.2 |     1.79 |    54 |
| day before CPI  | TLT   | 01-13 | 136 |    -4.1 |        3.2 |    -0.95 |    46 |
| day before CPI  | TLT   | 14-26 | 155 |     4   |        0.7 |     0.47 |    52 |
| day before CPI  | IEF   | 01-13 | 136 |    -1.6 |        2.4 |    -1.03 |    49 |
| day before CPI  | IEF   | 14-26 | 155 |     1.5 |        0.7 |     0.27 |    53 |
| jobs day        | SPY   | 01-13 | 155 |    -5.6 |        3.1 |    -0.84 |    52 |
| jobs day        | SPY   | 14-26 | 153 |     8   |        5.2 |     0.29 |    58 |
| jobs day        | QQQ   | 01-13 | 155 |   -18.7 |        4.1 |    -1.51 |    48 |
| jobs day        | QQQ   | 14-26 | 153 |     3.1 |        7.6 |    -0.36 |    57 |
| jobs day        | TLT   | 01-13 | 136 |    -9.9 |        3.4 |    -1.31 |    50 |
| jobs day        | TLT   | 14-26 | 153 |    -8.9 |        1.3 |    -1.13 |    45 |
| jobs day        | IEF   | 01-13 | 136 |    -2.3 |        2.5 |    -0.84 |    53 |
| jobs day        | IEF   | 14-26 | 153 |    -5.6 |        1.1 |    -1.5  |    46 |
| day before jobs | SPY   | 01-13 | 155 |    -7.6 |        3.2 |    -0.97 |    54 |
| day before jobs | SPY   | 14-26 | 153 |    -3.1 |        5.8 |    -0.96 |    55 |
| day before jobs | QQQ   | 01-13 | 155 |     2.3 |        3   |    -0.04 |    61 |
| day before jobs | QQQ   | 14-26 | 153 |    -7.9 |        8.1 |    -1.3  |    53 |
| day before jobs | TLT   | 01-13 | 136 |    -5.1 |        3.2 |    -1.03 |    45 |
| day before jobs | TLT   | 14-26 | 153 |     3.3 |        0.7 |     0.34 |    57 |
| day before jobs | IEF   | 01-13 | 136 |     0.6 |        2.3 |    -0.46 |    46 |
| day before jobs | IEF   | 14-26 | 153 |     2.3 |        0.7 |     0.51 |    52 |

PASS cells (same sign, |t|>=2 both): 0


Verdict: no cell with the same sign and |t| >= 2 in both periods. Day before CPI flipped sign (QQQ -27 bp t -2.0 in 2001-13, +30 bp t +1.8 in 2014-26). QQQ on CPI day +15/+18 bp (t 0.95 both) is the only consistent sign, too weak. FAIL.
