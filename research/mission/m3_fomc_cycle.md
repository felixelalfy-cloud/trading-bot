# FOMC cycle even/odd weeks (12 Dec 2026, worker) - FAIL (gone after publication)

| sym   | per                   |   even_n |   even_bp |   odd_bp |   diff_t |   even_sh |   odd_sh |
|:------|:----------------------|---------:|----------:|---------:|---------:|----------:|---------:|
| SPY   | 2005-16 (in paper)    |     1597 |       8.8 |     -2.3 |     2.5  |      1.1  |    -0.31 |
| SPY   | 2017-26 (after paper) |     1321 |       3   |      9.1 |    -1.32 |      0.42 |     1.24 |
| QQQ   | 2005-16 (in paper)    |     1597 |      11.2 |     -2.4 |     2.9  |      1.33 |    -0.31 |
| QQQ   | 2017-26 (after paper) |     1321 |       5.4 |     11   |    -0.96 |      0.6  |     1.19 |

By week of cycle (SPY, bp/day):
|   w |   05-16 |   17-26 |
|----:|--------:|--------:|
|   0 |    12.4 |    -0.6 |
|   1 |    -3.7 |    12.5 |
|   2 |     8.6 |     8.6 |
|   3 |    -4.8 |     8.2 |
|   4 |     8.4 |     3.1 |
|   5 |     3.5 |     2.9 |
|   6 |     0.6 |    -2.7 |
|   7 |   -15.6 |    -6.3 |

Verdict: inside the paper's sample (2005-16) even weeks beat odd weeks (SPY t 2.5, QQQ t 2.9); after it (2017-26) REVERSED (SPY t -1.3, QQQ t -1.0). Classic post-publication decay. FAIL.
