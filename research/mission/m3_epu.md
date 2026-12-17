# Economic Policy Uncertainty -> next 21d (17 Dec 2026, run J)

EPU data to 2026-12-15; now z = +1.25.

| asset | half | n | beta (bp per z) | t | top-20% z mean 21d | rest | diff t |
|---|---|---|---|---|---|---|---|
| SPY | 1994-2009 | 192 | +7 | +0.19 | +1.94% | +0.44% | +1.40 |
| SPY | 2010-2026 | 203 | +18 | +0.64 | +0.73% | +1.21% | -0.58 |
| QQQ | 1994-2009 | 130 | -21 | -0.28 | +1.11% | +0.14% | +0.49 |
| QQQ | 2010-2026 | 203 | +42 | +1.21 | +1.22% | +1.55% | -0.32 |
| TLT | 1994-2009 | 90 | +59 | +1.45 | +2.29% | +0.16% | +1.69 |
| TLT | 2010-2026 | 203 | -9 | -0.31 | -0.14% | +0.39% | -0.72 |
| GLD | 1994-2009 | 62 | +44 | +0.58 | +3.72% | +1.05% | +1.21 |
| GLD | 2010-2026 | 203 | +56 | +1.80 | +0.89% | +0.60% | +0.39 |

Verdict: FAIL. No cell has t >= 2; signs flip between halves (SPY/QQQ/TLT). Policy-uncertainty spikes carry no tradable premium beyond VIX. Now z +1.25 (high) = context only.
