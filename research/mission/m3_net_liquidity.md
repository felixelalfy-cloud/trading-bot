# Net liquidity (Fed balance sheet - TGA - RRP) and stocks (17 Dec 2026, run I)

'Net liquidity' = Fed balance sheet (WALCL) - Treasury General Account (WTREGEN) - reverse repo (RRPONTSYD) (17 Dec 2026, run I).
Popular claim (2021-23): stocks follow net liquidity. NEW data (FRED, weekly Wednesday levels, published Thursday 16:30 ET -> use from
Friday). Tests: (1) 4-week change of net liquidity (z vs 52w) -> next 4-week QQQ/SPY return, regression t; (2) in/out: hold QQQ when the
4w change > 0, else T-bills, weekly, 0.03%/side (Alpaca ETF). Periods 2003-14 / 2015-26. Pass = t >= 2 same sign both periods and
in/out Sharpe > buy & hold in both.

| sym   | period   |   beta_per_z_pct |     t |   time_in |   sharpe_inout |   sharpe_bh |   dd_inout |   dd_bh |
|:------|:---------|-----------------:|------:|----------:|---------------:|------------:|-----------:|--------:|
| QQQ   | 2003-14  |            -0.78 | -1.95 |        66 |           0.73 |        0.67 |      -48.7 |   -51.4 |
| QQQ   | 2015-26  |             0.84 |  2.09 |        52 |           0.58 |        0.77 |      -27   |   -35.1 |
| SPY   | 2003-14  |            -0.64 | -1.85 |        66 |           0.56 |        0.53 |      -44.8 |   -54.6 |
| SPY   | 2015-26  |             0.72 |  2.25 |        52 |           0.58 |        0.65 |      -32   |   -31.8 |

now: net liquidity 4w change 0.87%, z 0.42
