# Option D rotation leg with a mid-month trend stop (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): option D rotation leg with a mid-month trend stop (after the 2026 gold crash, m7_optd_2026.md).
Base = frozen option D (tools/optd_shadow.run: month-end, 50% vol-scaled QQQ + 50% better of TLT/GLD by 126d mom if > 0, 10-pt band,
1.40 EUR per ticket on 1,000 EUR, 0.05% spread). Variant S: on any day the held rotation asset closes below its N-day SMA (N = 100 / 50,
fixed in advance), move that 50% to money market until the next month-end decision (one extra ticket). Pass = Sharpe up AND max DD
better in BOTH 2006-15 and 2016-26.

| variant       | period   |   cagr_or_ret |   sharpe |   maxdd |
|:--------------|:---------|--------------:|---------:|--------:|
| base (frozen) | 2006-15  |          10.1 |     0.97 |   -15.5 |
| base (frozen) | 2016-26  |           9.3 |     0.85 |   -17.9 |
| base (frozen) | 2026 YTD |          -4.5 |   nan    |   -17.9 |
| stop SMA100   | 2006-15  |           7.6 |     0.81 |   -18.8 |
| stop SMA100   | 2016-26  |           9.9 |     0.96 |   -17.9 |
| stop SMA100   | 2026 YTD |           3.9 |   nan    |   -13.8 |
| stop SMA50    | 2006-15  |           7.9 |     0.89 |   -16.2 |
| stop SMA50    | 2016-26  |           8.5 |     0.88 |   -17   |
| stop SMA50    | 2026 YTD |           7.2 |   nan    |   -10.8 |

Verdict: FAIL (no change). The stop would have saved 2026 (YTD +3.9% / +7.2% instead of -4.5%, DD -13.8 / -10.8% instead of -17.9%),
but it costs in 2006-15 (Sharpe 0.97 -> 0.81 / 0.89, DD -15.5 -> -18.8 / -16.2%) and is mixed in 2016-26 (0.85 -> 0.96 / 0.88).
Fixing the rule after this year's loss would be fitting to 2026. Option D stays frozen.
