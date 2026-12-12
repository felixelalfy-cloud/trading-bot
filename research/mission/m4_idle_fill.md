| variant                 | period   |   cagr |   sharpe |   maxdd |    t |   avg_gross |
|:------------------------|:---------|-------:|---------:|--------:|-----:|------------:|
| core (live)             | 2006-15  |   14.7 |     1.01 |   -19   | 3.19 |        0.77 |
| core (live)             | 2016-26  |   27.5 |     1.44 |   -20.2 | 4.76 |        0.7  |
| F1 idle->QQQ if >SMA200 | 2006-15  |   16.2 |     1.03 |   -19.1 | 3.26 |        1.04 |
| F1 idle->QQQ if >SMA200 | 2016-26  |   27.3 |     1.31 |   -24.4 | 4.33 |        1.02 |
| F2 idle->SPY if >SMA200 | 2006-15  |   14.1 |     0.93 |   -21.9 | 2.94 |        1.03 |
| F2 idle->SPY if >SMA200 | 2016-26  |   28   |     1.4  |   -22.4 | 4.61 |        1.03 |
| F3 idle->QQQ always     | 2006-15  |   14.7 |     0.91 |   -26.4 | 2.87 |        1.11 |
| F3 idle->QQQ always     | 2016-26  |   22.8 |     1.07 |   -32   | 3.55 |        1.1  |

Verdict (12 Dec 2026, worker): keep idle cash. Filling it with QQQ/SPY adds little or no return (the fill shrinks exactly when MRD buys, so it trades daily) and lowers Sharpe (2016-26 1.44 -> 1.07-1.40) with deeper DD.
