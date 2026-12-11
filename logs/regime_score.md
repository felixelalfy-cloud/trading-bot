# Agent regime scorecard (paper)

_Updated 2026-12-11 21:02 UTC. Counting from 2026-11-16._

Does the agent's event check beat the fixed rule alone?

| | Result |
|---|---|
| Days scored | 18 (18 with an agent call) |
| Fixed TREND-A rule alone | -$1,058 |
| Same rule with the agent's size / veto | -$308 |
| **Agent effect** | **+$750** |
| Verdict | too early (<20 days) |

Context: TREND-A on QQQ, last 60 days: 23 trades, -0.84R in total.

## Claude bot real paper P&L by regime mode
| Mode | Days | Total | Per day |
|---|---|---|---|
| normal | 12 | -$213 | -$18 |
| event | 1 | -$157 | -$157 |

## Day by day
| Day | Regime | Size | TREND-A | Signal | Rule alone | With agent | Effect | Why |
|---|---|---|---|---|---|---|---|---|
| 2026-12-11 | normal | x1.00 | on | none (5 VWAP crosses) | +$0 | +$0 | +$0 | 10:07 check: no Fed decision or intraday decision. After Thu NQ -3.9%, NQ +0.3%, |
| 2026-12-10 | normal | x1.00 | on | none (move -0.33% too small / wrong side of VWAP) | +$0 | +$0 | +$0 | 10:07 check: no Fed decision or intraday decision. CPI 3.7% out 08:30 (data day  |
| 2026-12-09 | event | x1.00 | OFF | LONG (stop) | -$750 | +$0 | +$750 | FOMC decision day: hike 14:00 NY (~96% priced on Polymarket), Powell 14:30. QQQ  |
| 2026-12-08 | normal | x1.00 | on | none (move +0.08% too small / wrong side of VWAP) | +$0 | +$0 | +$0 | 10:07 check: no Fed decision today (meeting day 1, hike Wed 14:00). NQ +0.8%, QQ |
| 2026-12-07 | normal | x1.00 | on | none (move -0.04% too small / wrong side of VWAP) | +$0 | +$0 | +$0 | 10:07 check: no Fed decision or intraday decision today. QQQ -1.1%, NVDA -6.1%,  |
| 2026-12-04 | normal | x1.00 | on | SHORT (stop) | -$750 | -$750 | +$0 | 10:07 check: no Fed decision or intraday decision. QQQ -2.7%, NVDA -8%, SMH -6.5 |
| 2026-12-03 | normal | x1.00 | on | LONG (15:35 close) | +$442 | +$442 | +$0 | 10:07 check: no Fed decision or intraday decision. Nasdaq -0.6%, NVDA -3.3%, VIX |
| 2026-12-02 | normal | x1.00 | on | none (move -0.39% too small / wrong side of VWAP) | +$0 | +$0 | +$0 | 10:07 check: no Fed decision or intraday decision. QQQ -0.5%, NVDA -3.9%, SMH -2 |
| 2026-12-01 | normal | x1.00 | on | none (move +0.08% too small / wrong side of VWAP) | +$0 | +$0 | +$0 | 10:07 check: no Fed decision or intraday decision. QQQ +0.8%, NVDA +3.6%, SMH +2 |
| 2026-11-30 | normal | x1.00 | on | none (3 VWAP crosses) | +$0 | +$0 | +$0 | 10:07 check: no Fed decision or intraday event. QQQ ~+0.5%, chips SMH +1.5% (Met |
| 2026-11-25 | normal | x1.00 | on | SHORT (stop) | -$750 | -$750 | +$0 | 10:07 check: no Fed decision or intraday event. Nasdaq ~-3.3%, VIX ~31, NVDA ~-8 |
| 2026-11-24 | normal | x1.00 | on | none (5 VWAP crosses) | +$0 | +$0 | +$0 | 10:07 check: no Fed decision or intraday event. Nasdaq opens lower, NVDA ~-5% an |
| 2026-11-23 | normal | x1.00 | on | none (3 VWAP crosses) | +$0 | +$0 | +$0 | 10:07 check: no Fed decision or intraday event. NVDA +30% after board reinstated |
| 2026-11-20 | normal | x1.00 | on | SHORT (target) | +$1,500 | +$1,500 | +$0 | 10:07 check: no Fed decision or intraday event; Nasdaq opened ~-0.7 to -1.4% as  |
| 2026-11-19 | event | x0.50 | on | none (5 VWAP crosses) | +$0 | +$0 | +$0 | 10:07 check: largest IPO ever (Anthropic, ~$81B raised) first trade set ~10:00 N |
| 2026-11-18 | normal | x1.00 | on | none (3 VWAP crosses) | +$0 | +$0 | +$0 | 10:07 check: no Fed decision or intraday event; S&P/Nasdaq open modestly higher, |
| 2026-11-17 | normal | x1.00 | on | none (4 VWAP crosses) | +$0 | +$0 | +$0 | 10:07 check: no event open in US hours, no unprecedented shock; software selloff |
| 2026-11-16 | normal | x1.00 | on | SHORT (stop) | -$750 | -$750 | +$0 | 10:07 check: no event open in US hours and no shock headline; Nasdaq lower at th |
