# VIX futures expiry cycle (12 Dec 2026, worker) - FAIL

| sym   | per     | bucket                    |   n |    bp |   rest_bp |   diff_t |
|:------|:--------|:--------------------------|----:|------:|----------:|---------:|
| VIXY  | 2012-18 | first 5 days after expiry | 365 | -27.6 |     -31   |     0.14 |
| VIXY  | 2012-18 | mid                       | 727 | -19.7 |     -39.7 |     1.03 |
| VIXY  | 2012-18 | last 5 days before expiry | 365 | -47.3 |     -24.8 |    -1.01 |
| VIXY  | 2012-18 | expiry day                |  73 | -61.8 |     -28.6 |    -0.62 |
| VIXY  | 2019-26 | first 5 days after expiry | 475 |  -4.2 |     -17.4 |     0.58 |
| VIXY  | 2019-26 | mid                       | 953 | -15.7 |     -12.9 |    -0.13 |
| VIXY  | 2019-26 | last 5 days before expiry | 475 | -29.1 |      -9.6 |    -0.77 |
| VIXY  | 2019-26 | expiry day                |  95 |  23.8 |     -16.2 |     0.82 |
| SVXY  | 2012-18 | first 5 days after expiry | 365 |  25   |      26.9 |    -0.08 |
| SVXY  | 2012-18 | mid                       | 727 |  15.9 |      35.9 |    -1.02 |
| SVXY  | 2012-18 | last 5 days before expiry | 365 |  42.2 |      21.5 |     0.93 |
| SVXY  | 2012-18 | expiry day                |  73 |  59.2 |      24.8 |     0.64 |
| SVXY  | 2019-26 | first 5 days after expiry | 475 |   2.4 |       8.9 |    -0.56 |
| SVXY  | 2019-26 | mid                       | 953 |   8.5 |       6.4 |     0.2  |
| SVXY  | 2019-26 | last 5 days before expiry | 475 |  14.3 |       5.2 |     0.71 |
| SVXY  | 2019-26 | expiry day                |  95 | -13.3 |       8.4 |    -0.88 |

Verdict: no bucket with |t| >= 2. Only consistent sign: SVXY in the last 5 days before expiry +42/+14 bp vs +22/+5 (t 0.93/0.71) - too weak, and SVXY's tail risk (Feb 2018) stays. FAIL.
