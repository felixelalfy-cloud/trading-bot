| rule                           | period   |   cagr |   sharpe |   maxdd |     t |
|:-------------------------------|:---------|-------:|---------:|--------:|------:|
| MRD live                       | 2000-04  |    5.9 |     0.35 |   -35.7 |  0.79 |
| MRD live                       | 2005-15  |    7.6 |     0.65 |   -15.8 |  2.14 |
| MRD live                       | 2016-26  |   23.3 |     1.36 |   -19.3 |  4.48 |
| K1 equity > SMA100             | 2000-04  |    0.3 |     0.09 |   -38.4 |  0.21 |
| K1 equity > SMA100             | 2005-15  |    1.5 |     0.21 |   -24.8 |  0.69 |
| K1 equity > SMA100             | 2016-26  |   12.4 |     0.96 |   -21.2 |  3.18 |
| K2 pause DD<-15%, resume >-10% | 2000-04  |   -1.6 |    -0.03 |   -34.9 | -0.07 |
| K2 pause DD<-15%, resume >-10% | 2005-15  |    6.9 |     0.6  |   -17.8 |  2    |
| K2 pause DD<-15%, resume >-10% | 2016-26  |   21.8 |     1.33 |   -17.6 |  4.38 |

time paused: K1 23%, K2 2% (2005-26)

Verdict (12 Dec 2026, worker): NO kill switch. Pausing MRD after losses cuts return and does not cut the crash drawdown
(K1: 2000-04 DD -38% vs -36%, Sharpe 0.65 -> 0.21 in 2005-15; K2: DD -35% vs -36%, Sharpe slightly lower everywhere).
Dip-buying recovers fastest right after its losses, so stopping then locks in the loss. Control risk by SIZE (how much capital), not by switching off.
