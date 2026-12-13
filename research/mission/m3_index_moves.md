# S&P 400 index moves, excess vs SPY in % (13 Dec 2026)

S&P 400 index changes 2012-26 (Wikipedia changes table, 'Market capitalization change' rows only) - 13 Dec 2026, worker.
Groups: ADD (added to 400; includes demotions from the 500), DEL->500 (removed from 400 and now in S&P 500 = promotion),
DEL->down (removed, not in S&P 500 now = demoted to 600 or later gone). Day 0 = effective date in the table.
Excess vs SPY, cumulative, windows: -5..-1, 0..+19, 0..+59 (entry close of day 0 -> exit close of day h).
Caveats: names with no Yahoo history (acquired/delisted) drop out -> survivorship bias UP for DEL->down.

| grp       | period   |   n | pre            | d0             | p20            | p60            |
|:----------|:---------|----:|:---------------|:---------------|:---------------|:---------------|
| ADD       | 2012-18  |  35 | +0.47 (t 0.5)  | +0.31 (t 0.9)  | +0.03 (t 0.0)  | +5.32 (t 2.0)  |
| ADD       | 2019-26  | 206 | +0.71 (t 1.4)  | +0.08 (t 0.4)  | +0.89 (t 1.1)  | +0.34 (t 0.2)  |
| DEL->500  | 2012-18  |  16 | -2.49 (t -3.8) | +0.44 (t 0.9)  | -0.96 (t -0.7) | +0.58 (t 0.2)  |
| DEL->500  | 2019-26  |  43 | +1.24 (t 1.3)  | +0.34 (t 0.7)  | +0.96 (t 0.5)  | +1.58 (t 0.4)  |
| DEL->down | 2012-18  |  14 | -1.93 (t -1.9) | +0.50 (t 0.6)  | +1.95 (t 0.5)  | -2.04 (t -0.3) |
| DEL->down | 2019-26  | 163 | +1.83 (t 2.6)  | -0.25 (t -1.1) | -0.34 (t -0.3) | -1.56 (t -0.7) |
