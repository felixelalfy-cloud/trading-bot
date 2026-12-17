# MRD on EWJ (17 Dec 2026, run M)

Tradable on Alpaca = EWJ (NY hours, asynchronous to Tokyo). Live MRD rule on EWJ: buy close if IBS < 0.3 OR (RSI2 < 20 AND close > SMA200),
hold while signal on (exit next close when signal off), 0.03%/side. Also SPY for comparison. Halves 2000-07 / 2008-26 (2008-26 is where
the KF data said 'works' -> only the 2000-07 half and EWJ's own NY-close behaviour are new). Pass = Sharpe >= 0.8 and t >= 2 in 2008-26,
and > 0 in 2000-07, and correlation to the live QQQ MRD < 0.5.

| sym   | period   |   sharpe |    t |   cagr |    dd |   expo |
|:------|:---------|---------:|-----:|-------:|------:|-------:|
| EWJ   | 2000-07  |     1.19 | 3.35 |   15.7 | -14.6 |   0.32 |
| EWJ   | 2008-26  |     0.83 | 3.61 |   10.1 | -21.7 |   0.32 |
| SPY   | 2000-07  |     0.42 | 1.17 |    4.1 | -24.8 |   0.33 |
| SPY   | 2008-26  |     0.63 | 2.74 |    7.3 | -17.6 |   0.31 |
| QQQ   | 2000-07  |     0.66 | 1.87 |   13.2 | -29.3 |   0.36 |
| QQQ   | 2008-26  |     1.02 | 4.45 |   14.5 | -17.3 |   0.32 |

Correlation 2008-26:

|     |   EWJ |   SPY |   QQQ |
|:----|------:|------:|------:|
| EWJ |  1    |  0.6  |  0.53 |
| SPY |  0.6  |  1    |  0.81 |
| QQQ |  0.53 |  0.81 |  1    |
