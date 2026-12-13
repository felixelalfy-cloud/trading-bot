# Engine P&L from the live code replay 2023-26 (13 Dec 2026)

P&L of the LIVE engine code's holdings 2023-2026 (from m4_replay.py + m4_replay_pead.py) (13 Dec 2026, worker).
Weights as live: mrd 1/3 each, rot 0.5, tme 0.5, auct -0.5 (SPTL), PEAD 10% strong / 5% weak. Position after day D's
close earns D -> D+1 (dividend-adjusted closes). Cost 3 bp per side on every weight change. No gross cap applied (reported).
This is 'what the paper account would have made with today's code', an in-sample yardstick for M4 (rules were fit partly on it).

| series             | period   |   ret_pct |   sharpe |   maxdd_pct |    t |
|:-------------------|:---------|----------:|---------:|------------:|-----:|
| engine (live code) | 2023     |      39.3 |     1.93 |       -10.6 | 1.92 |
| engine (live code) | 2024     |      54.1 |     2.14 |       -11.6 | 2.14 |
| engine (live code) | 2025     |      96   |     2.57 |       -12.4 | 2.56 |
| engine (live code) | 2026     |      12.3 |     0.55 |       -23.4 | 0.54 |
| engine (live code) | all      |      48.5 |     1.71 |       -23.4 | 3.38 |
| QQQ buy&hold       | 2023     |      53.3 |     2.49 |       -10.8 | 2.48 |
| QQQ buy&hold       | 2024     |      27.5 |     1.45 |       -13.6 | 1.45 |
| QQQ buy&hold       | 2025     |      20.8 |     0.92 |       -22.8 | 0.92 |
| QQQ buy&hold       | 2026     |       4.8 |     0.33 |       -19.9 | 0.32 |
| QQQ buy&hold       | all      |      25.9 |     1.2  |       -22.8 | 2.37 |

Per sleeve (cost included):

| sleeve   |   pnl_pct_per_yr |   sharpe |
|:---------|-----------------:|---------:|
| mrd      |            20.75 |     1.15 |
| rot      |             8.85 |     0.96 |
| tme      |             0.9  |     0.42 |
| auct     |             1.64 |     0.46 |
| pead     |            10.52 |     1.44 |

Beta to QQQ 0.83, alpha +21.8%/yr (t 2.41). Gross exposure: median 1.20x, max 2.62x, days > 1.9x: 157.
