# Independent audit of plan v3s (chat session 10 Nov 2026)

Re-implemented from the plan text (not from research/worker code). Data: HF mdelcristo/NQ-F_1min_OHLCV_Parquet, 2015-01..2025-07-24,
2,631 full RTH days (2,571 after 60-day warm-up). Signals on 5-min bars, exits walked on 1-min bars (stop checked before target).
Costs: $1.90 round-turn commission per MNQ (official Top One table) + 1 tick slippage on entry, stop and time exits.
Paths in the scripts point to /home/claude/data and /home/claude/audit (rebuild with research/worker/build.py first).

## Per-trade edge
| Setup | n | mean R | t | years + | 2015-20 | 2021-25 |
|---|---|---|---|---|---|---|
| TREND-A, no cross filter | 989 | +0.138 | 3.20 | 9/11 | +0.100 | +0.173 |
| TREND-A, <=2 crosses (v3s) | 786 | +0.175 | 3.59 | 10/11 | +0.115 | +0.233 |
| TREND11, no filter | 2083 | +0.021 | 0.70 | 6/11 | -0.025 | +0.078 |
| TREND11, <=4 crosses (v3s) | 1697 | +0.044 | 1.30 | 6/11 | +0.001 | +0.101 |
TREND-A v3s 95% bootstrap CI for mean R: +0.08..+0.27. Long +0.173 (n 412), short +0.177 (n 374).
Walk-forward (each year 2018-2025 trades the best of 60 grid cells chosen on earlier years only): n=454, +0.218R, t=3.30.
All 60 grid cells (threshold 0.2-0.6%, stop 0.2/0.25/0.33, target 2/3R, cross filter on/off) are positive on the full sample.
=> TREND-A is a real but small edge. TREND11 is not distinguishable from zero.

## Eval pass rate, STATIC $48,000 floor, $750 risk, integer MNQ, room-$150 rule (all start days)
| Variant | 10 trading days | 21 trading days | coin-flip direction 10d / 21d (300 seeds) | p |
|---|---|---|---|---|
| v3s | 26.4% | 37.5% | 20.9% (sd 1.7) / 29.1% (sd 2.3) | <0.004 |
| v2 | 28.2% | 36.2% | 22.9% / 28.9% | <=0.007 |
| TREND-A only | 6.7% | 20.8% | 5.0% / 14.6% | |
| TREND11 only | 18.2% | 33.2% | 15.6% / 26.1% | |
Trailing floor: v3s 23.3% (10d) / 29.5% (21d). Non-overlapping windows: 70/255 (10d), 47/122 (21d).
Null model = same days/times/stops, ONE coin flip per day for both setups (independent flips per setup hedge each other and understate the null).
Earlier figures in worker_notes (29.6% / 31.8% at 10d, 40.6% at 21d) are 3-5 points too high vs this 1-min-exit model.

## Funded phase (EOD trailing $2,000 locking at $50,100; scaling 10/20/30 MNQ; payout needs balance >= $52,500, 5 days >= $250,
best day <= 40% of cycle profit, request $500-$1,500, 90% split), 60 trading days after funding, stop rescaled to today's 154 pts
| Size | >=1 payout | avg gross paid |
|---|---|---|
| 1 MNQ (~$308 risk) | 30.1% | $552 |
| 2 MNQ (~$616 risk) | 17.9% | $363 |
| coin-flip direction, 1 MNQ | 17.2% | $271 |
Chained (eval 21d at 2 MNQ -> funded at 1 MNQ): P(pass) 37.8%, P(payout | funded) 29.5%, P(any payout per account) ~11%,
EV ~ +$127 per account before the $39 (activation $141.75 included). With coin-flip direction ~ +$30 (below the $39).
=> Funded phase: 1 MNQ, not 2 (40% consistency rule). The sim never "breaches" because of the room rule: failures are dead accounts.

## Not tested here
No data after 24 Jul 2025 in this audit (worker's fresh Sep-Nov 2026 sample: TREND-A -0.15R, n=17: too small either way).
Real-time equity breach with two open positions is covered only through the size rule, not tick by tick.
