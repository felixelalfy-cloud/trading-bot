| variant                       | period   |   cagr |   sharpe |   maxdd |    t |   sum_pct_yr |
|:------------------------------|:---------|-------:|---------:|--------:|-----:|-------------:|
| live (close->close)           | 2005-15  |    7.6 |     0.65 |   -15.8 | 2.14 |          8.2 |
| live (close->close)           | 2016-26  |   23.3 |     1.36 |   -19.3 | 4.48 |         22.1 |
| exit at next open             | 2005-15  |    0.7 |     0.13 |   -15.8 | 0.42 |          0.9 |
| exit at next open             | 2016-26  |    5.3 |     0.54 |   -15.3 | 1.8  |          5.6 |
| overnight part, gross         | 2005-15  |    5.9 |     0.85 |   -11.9 | 2.81 |          6   |
| overnight part, gross         | 2016-26  |   10.5 |     1.01 |   -13.6 | 3.32 |         10.5 |
| next-day intraday part, gross | 2005-15  |    4.9 |     0.5  |   -12.1 | 1.66 |          5.3 |
| next-day intraday part, gross | 2016-26  |   15   |     1.18 |   -21.7 | 3.91 |         14.7 |

Verdict (12 Dec 2026, worker): keep live close->close. MRD's edge is split: overnight part ~6 / 10.5 %/yr gross, next-day part ~5 / 15 %/yr.
Exiting at the next open throws away the next-day half and pays a round trip every signal day (no re-signal holding): Sharpe 0.13 / 0.54.
