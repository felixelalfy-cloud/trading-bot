# M7: stops / vol skip on yield-futures legs, 1 contract, 2006-26 (13 Dec 2026)

| leg        | rule      |   trades |   usd_yr_06-15 |   sharpe_06 |   usd_yr_16-26 |   sharpe_16 |   max_dd |   worst_trade |
|:-----------|:----------|---------:|---------------:|------------:|---------------:|------------:|---------:|--------------:|
| tme DGS5   | none      |      252 |            376 |        1.03 |            289 |        0.93 |     -658 |          -294 |
| tme DGS5   | stop -60  |      252 |            270 |        0.8  |            251 |        0.83 |     -817 |          -224 |
| tme DGS5   | stop -100 |      252 |            327 |        0.94 |            262 |        0.85 |     -717 |          -224 |
| tme DGS5   | stop -150 |      252 |            346 |        0.96 |            269 |        0.88 |     -776 |          -284 |
| tme DGS5   | vol skip  |      197 |            238 |        0.82 |            180 |        0.68 |     -785 |          -294 |
| auct DGS30 | none      |      264 |            286 |        0.69 |            303 |        0.66 |     -741 |          -224 |
| auct DGS30 | stop -60  |      264 |            218 |        0.59 |            148 |        0.38 |     -796 |          -314 |
| auct DGS30 | stop -100 |      264 |            201 |        0.51 |            244 |        0.58 |     -906 |          -314 |
| auct DGS30 | stop -150 |      264 |            209 |        0.53 |            253 |        0.59 |     -766 |          -314 |
| auct DGS30 | vol skip  |      210 |            147 |        0.44 |            162 |        0.39 |     -741 |          -224 |

Daily-close stop (real intraday stops fill worse on gaps). Keep a rule only if it helps Sharpe in BOTH halves and cuts max DD.
