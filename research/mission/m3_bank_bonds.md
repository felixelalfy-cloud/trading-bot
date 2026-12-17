# Bank Treasury purchases (H.8) -> TLT (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): do US commercial banks' Treasury/agency purchases (Fed H.8 weekly, FRED TASACBW027SBOG, level in $bn,
week ending Wednesday, published the following Friday ~16:15) predict long Treasuries? Signal at the close of the Monday after
publication (safe lag): 4-week and 13-week % change of holdings. Next-week (5 trading days) and next-month TLT return; OLS t.
Also a switch: hold TLT only when the 13-week change > 0. Periods 2004-14 / 2015-26. Note: H.8 is revised; FRED has the latest
vintage, not real-time -> a pass would need ALFRED vintages.

| period   | signal       | horizon   |    n |   slope_bp_per_sd |      t |   switch_sharpe |   tlt_sharpe |
|:---------|:-------------|:----------|-----:|------------------:|-------:|----------------:|-------------:|
| 2004-14  | c4           | next 5d   |  554 |              11.7 |   1.44 |          nan    |       nan    |
| 2004-14  | c4           | next 21d  |  132 |              90   |   2.74 |          nan    |       nan    |
| 2004-14  | c13          | next 5d   |  554 |              11.3 |   1.4  |          nan    |       nan    |
| 2004-14  | c13          | next 21d  |  132 |              37.1 |   1.1  |          nan    |       nan    |
| 2004-14  | switch c13>0 | daily     | 2769 |             nan   | nan    |            0.53 |         0.62 |
| 2015-26  | c4           | next 5d   |  601 |               3.4 |   0.43 |          nan    |       nan    |
| 2015-26  | c4           | next 21d  |  143 |              12.1 |   0.36 |          nan    |       nan    |
| 2015-26  | c13          | next 5d   |  601 |              -3.2 |  -0.41 |          nan    |       nan    |
| 2015-26  | c13          | next 21d  |  143 |             -24.3 |  -0.73 |          nan    |       nan    |
| 2015-26  | switch c13>0 | daily     | 3007 |             nan   | nan    |           -0.01 |         0.01 |

Verdict: FAIL. Positive in 2004-14 (4-week change -> next month +90 bp/sd, t 2.7, revised data), gone in 2015-26 (t -0.7..0.4); the
13-week switch does not beat buy-and-hold TLT in either period (0.53 vs 0.62; -0.01 vs 0.01).
