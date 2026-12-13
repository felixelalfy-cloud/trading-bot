# PEAD late (catch-up) entry: excess vs SPY to day 40, after 0.10% cost

1419 live-rule events.

| period | n | k=0 (live) | k=1 | k=2 | k=3 | k=5 | k=10 | t(k=3) |
|---|---|---|---|---|---|---|---|---|
| 2004-2012 | 519 | +2.43 | +2.20 | +2.27 | +2.33 | +2.03 | +1.80 | 4.27 |
| 2013-2019 | 400 | +1.59 | +1.18 | +1.11 | +1.03 | +1.12 | +1.04 | 2.09 |
| 2020-2026 | 500 | +0.92 | +0.79 | +0.74 | +0.66 | +0.63 | +0.58 | 0.63 |
| 2004-2026 | 1419 | +1.66 | +1.42 | +1.40 | +1.37 | +1.28 | +1.15 | 3.94 |
| strong only 2004-26 | 970 | +2.22 | +1.82 | +1.84 | +1.78 | +1.62 | +1.53 | |

Note: raw excess (not minus the all-event baseline like pead_late.md). Same picture as pead_late.md: a late entry keeps ~80% at k=1-3
(all strong events 2004-26: 2.22 -> 1.82/1.84/1.78), fading to ~70% at k=5-10; 2020-26 weakest (0.92 -> 0.66, t 0.6).
DECISION: keep the engine's 1-day strong-only catch-up; extending to 2-5 missed days is worth ~0.1% of the account per missed strong event
(~1-2/week only while the engine is off) -> not worth new engine code. No change.
