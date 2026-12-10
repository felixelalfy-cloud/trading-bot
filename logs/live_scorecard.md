# Live scorecard (paper, Claude bot)

_Updated 2026-12-10 00:19 UTC by tools/live_scorecard.py. Trades re-scored on yfinance 5-min prices (entry next bar, exit stop/target/15:35, original 2R targets). Planned risk in $, not real fills._

## By setup tag

| Tag | Trades | Total R | Avg R | Win % | $ (planned risk) | Last 20d R | Before R |
|---|---|---|---|---|---|---|---|
| TREND-A | 4 | +0.49 | +0.12 | 50% | -727 | -1.50 | +1.99 |
| event | 2 | -0.50 | -0.25 | 0% | -25 | -0.50 | +0.00 |
| gapfade_L | 2 | +0.03 | +0.01 | 50% | +12 | +0.00 | +0.03 |
| gapfade_S | 1 | -0.75 | -0.75 | 0% | -54 | +0.00 | -0.75 |
| news | 7 | +3.17 | +0.45 | 43% | +421 | +3.17 | +0.00 |
| newsreact | 19 | +2.85 | +0.15 | 42% | -62 | +2.85 | +0.00 |
| rs | 3 | +0.19 | +0.06 | 33% | -14 | +0.19 | +0.00 |
| weak_S | 13 | -0.40 | -0.03 | 46% | -493 | +0.71 | -1.11 |
| **all** | 51 | +5.07 | +0.10 | 41% | -942 | | |

Real Claude-bot P&L (state/claude_daily.json), last 20 trading days: **$-1,131**.

## Trade list

| Day | Time | Tag | Symbol | Side | R | $ | Exit |
|---|---|---|---|---|---|---|---|
| 2026-11-03 | 09:54 | news | PLTR | S | +0.00 | +0 | never filled |
| 2026-11-04 | 09:44 | news | PLTR | S | +0.00 | +0 | never filled |
| 2026-11-04 | 09:54 | gapfade_L | TSLA | L | +0.24 | +35 | 15:35 |
| 2026-11-04 | 09:54 | weak_S | DELL | S | +0.67 | +95 | 15:35 |
| 2026-11-04 | 11:54 | weak_S | LMT | S | +0.57 | +112 | 15:35 |
| 2026-11-04 | 11:54 | weak_S | OXY | S | -0.01 | -2 | 15:35 |
| 2026-11-06 | 09:55 | gapfade_S | ABNB | S | -0.75 | -54 | stop |
| 2026-11-06 | 14:55 | weak_S | ISRG | S | -0.08 | -6 | 15:35 |
| 2026-11-09 | 09:55 | gapfade_L | NVDA | L | -0.21 | -23 | 15:35 |
| 2026-11-09 | 11:57 | weak_S | BABA | S | +0.14 | +14 | 15:35 |
| 2026-11-10 | 09:56 | weak_S | NVDA | S | -0.54 | -253 | stop |
| 2026-11-10 | 09:56 | weak_S | TGT | S | -0.97 | -227 | stop |
| 2026-11-10 | 11:58 | weak_S | DELL | S | -0.40 | -74 | 15:35 |
| 2026-11-10 | 12:40 | weak_S | DELL | S | -0.47 | -177 | 15:35 |
| 2026-11-12 | 10:33 | TREND-A | QQQM | L | +1.99 | +561 | target |
| 2026-11-13 | 10:28 | TREND-A | TQQQ | S | -1.02 | -765 | stop |
| 2026-11-16 | 09:56 | weak_S | RBLX | S | +0.19 | +20 | 15:35 |
| 2026-11-16 | 10:12 | TREND-A | TQQQ | S | -0.70 | -527 | stop |
| 2026-11-16 | 11:55 | weak_S | ARM | S | +0.44 | +35 | 15:35 |
| 2026-11-16 | 11:55 | weak_S | HOOD | S | +0.60 | +48 | 15:35 |
| 2026-11-17 | 09:56 | news | CRM | S | +1.08 | +322 | 15:35 |
| 2026-11-17 | 09:56 | news | NOW | S | +0.96 | +191 | 15:35 |
| 2026-11-17 | 11:55 | weak_S | HOOD | S | -0.52 | -78 | 15:35 |
| 2026-11-18 | 09:57 | newsreact | NVDA | S | +0.79 | +28 | 15:35 |
| 2026-11-18 | 09:57 | rs | CRM | S | -0.24 | -19 | 15:35 |
| 2026-11-18 | 11:57 | news | UNH | S | +1.81 | +120 | target |
| 2026-11-18 | 11:57 | rs | COIN | S | -0.01 | -0 | 15:35 |
| 2026-11-19 | 09:56 | newsreact | PDD | L | -0.24 | -35 | 15:35 |
| 2026-11-19 | 09:56 | newsreact | PANW | L | -1.84 | -221 | stop |
| 2026-11-19 | 11:56 | rs | AMD | S | +0.44 | +5 | 15:35 |
| 2026-11-20 | 09:55 | newsreact | MU | S | +2.94 | +62 | target |
| 2026-11-20 | 11:59 | newsreact | AMD | S | +0.68 | +14 | 15:35 |
| 2026-11-23 | 09:55 | newsreact | NVDA | L | -0.34 | -33 | 15:35 |
| 2026-11-23 | 09:55 | newsreact | CRWD | S | -0.15 | -9 | 15:35 |
| 2026-11-24 | 09:57 | newsreact | DELL | S | +0.40 | +26 | 15:35 |
| 2026-11-24 | 11:57 | event | NVDA | S | -0.50 | -25 | 15:35 |
| 2026-11-24 | 11:57 | newsreact | MU | S | -0.05 | -7 | 15:35 |
| 2026-11-25 | 09:57 | news | NVDA | S | +0.00 | +0 | never filled |
| 2026-11-25 | 09:57 | newsreact | ORCL | S | +0.00 | +0 | never filled |
| 2026-11-25 | 10:10 | TREND-A | TQQQ | S | +0.22 | +4 | stop |
| 2026-11-25 | 11:58 | newsreact | MU | S | +0.00 | +0 | never filled |
| 2026-11-25 | 11:58 | event | LRCX | S | +0.00 | +0 | never filled |
| 2026-11-27 | 09:57 | newsreact | NVDA | S | +0.00 | +0 | never filled |
| 2026-12-01 | 11:56 | newsreact | AMD | L | +0.33 | +93 | 15:35 |
| 2026-12-02 | 10:09 | news | NVDA | S | -0.69 | -212 | 15:35 |
| 2026-12-02 | 11:55 | newsreact | F | S | +0.51 | +157 | 15:35 |
| 2026-12-03 | 09:55 | newsreact | PANW | L | -0.12 | -39 | 15:35 |
| 2026-12-03 | 09:55 | newsreact | MSTR | S | -0.34 | -111 | 15:35 |
| 2026-12-03 | 11:56 | newsreact | IBM | L | +0.25 | +50 | 15:35 |
| 2026-12-04 | 09:56 | newsreact | AMD | S | -0.56 | -168 | 15:35 |
| 2026-12-04 | 09:56 | newsreact | AVGO | S | +0.59 | +131 | 15:35 |
