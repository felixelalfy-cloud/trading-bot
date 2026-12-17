# Real-time Sahm rule -> stocks (17 Dec 2026, run J)

Sahm (real-time) latest -0.03 (2026-11).

| asset | half | threshold | months out | B&H Sharpe | rule Sharpe | B&H DD | rule DD | B&H CAGR | rule CAGR |
|---|---|---|---|---|---|---|---|---|---|
| ^GSPC | 1960-1992 | 0.3 | 38% | 0.50 | 0.24 | -46% | -30% | 6.5% | 2.1% |
| ^GSPC | 1960-1992 | 0.5 | 30% | 0.50 | 0.23 | -46% | -46% | 6.5% | 2.1% |
| ^GSPC | 1993-2026 | 0.3 | 22% | 0.63 | 0.75 | -53% | -25% | 8.5% | 8.6% |
| ^GSPC | 1993-2026 | 0.5 | 14% | 0.63 | 0.76 | -53% | -25% | 8.5% | 9.0% |
| QQQ | 2000-2012 | 0.3 | 37% | 0.07 | 0.20 | -81% | -64% | -1.8% | 1.9% |
| QQQ | 2000-2012 | 0.5 | 28% | 0.07 | 0.25 | -81% | -64% | -1.8% | 2.9% |
| QQQ | 2013-2026 | 0.3 | 17% | 1.06 | 0.88 | -33% | -33% | 18.7% | 14.1% |
| QQQ | 2013-2026 | 0.5 | 9% | 1.06 | 0.91 | -33% | -33% | 18.7% | 15.0% |

Verdict: FAIL. Helps only 1993-2012 (2001/2008 recessions); halves Sharpe 1960-92 (0.50 -> 0.23) and costs QQQ ~4%/yr in 2013-26 (Covid false alarm, out during the rebound). Not added to option D (its vol sizing already cuts in crashes).
