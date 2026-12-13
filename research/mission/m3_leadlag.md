# Lead-lag between ETFs (13 Dec 2026)

Lead-lag (Lo-MacKinlay cross-autocorrelation) - 13 Dec 2026, worker.
Does a big-cap index's return today predict a laggier asset tomorrow, beyond the laggard's own return?
Pairs fixed in advance: SPY->IWM, QQQ->SMH, SPY->EFA, SPY->EEM, SPY->HYG, TLT->LQD, SPY->XLU, QQQ->IWM.
Regression y(t+1) = a + b1 x(t) + b2 y(t). Trade: long/short laggard next day by sign(x(t)-y(t)) if |x-y| > 1 sd,
cost 0.03%/side. Halves 2004-14 / 2015-26.

| pair     | period   |    b_x |   t_x |   b_own |   trade_days |   bp_per_trade |   sharpe |
|:---------|:---------|-------:|------:|--------:|-------------:|---------------:|---------:|
| SPY->IWM | 2004-14  | -0.197 | -3.3  |   0.063 |          693 |            5.7 |     0.14 |
| SPY->IWM | 2015-26  | -0.209 | -4.57 |   0.081 |          796 |          -10.4 |    -0.58 |
| QQQ->SMH | 2004-14  | -0.044 | -0.99 |  -0.047 |          681 |            2.5 |     0.02 |
| QQQ->SMH | 2015-26  | -0.184 | -3.31 |  -0.016 |          762 |           18   |     0.51 |
| SPY->EFA | 2004-14  | -0.087 | -1.57 |  -0.058 |          763 |           10.5 |     0.35 |
| SPY->EFA | 2015-26  | -0.072 | -2.17 |  -0.024 |          757 |           -4.6 |    -0.38 |
| SPY->EEM | 2004-14  | -0.425 | -6.67 |   0.1   |          588 |           16.7 |     0.36 |
| SPY->EEM | 2015-26  | -0.15  | -4.52 |  -0.008 |          799 |           -6.9 |    -0.45 |
| SPY->HYG | 2004-14  |  0.104 |  5.76 |  -0.114 |          366 |           20.6 |     0.9  |
| SPY->HYG | 2015-26  | -0.095 | -7.49 |   0.173 |          631 |          -11.4 |    -1.34 |
| TLT->LQD | 2004-14  |  0.028 |  2.24 |  -0.113 |          475 |           -2.9 |    -0.33 |
| TLT->LQD | 2015-26  | -0.02  | -1.4  |   0.116 |          625 |           -7.9 |    -0.95 |
| SPY->XLU | 2004-14  | -0.019 | -0.76 |  -0.076 |          707 |           -4.7 |    -0.37 |
| SPY->XLU | 2015-26  | -0.044 | -1.91 |  -0.054 |          802 |            0   |    -0.12 |
| QQQ->IWM | 2004-14  | -0.027 | -0.57 |  -0.058 |          698 |            4.7 |     0.11 |
| QQQ->IWM | 2015-26  | -0.087 | -3.04 |   0.004 |          761 |           -4.8 |    -0.31 |
