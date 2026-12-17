# Live PEAD rule on a broad universe, Nasdaq surprises (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): independent re-test of the LIVE PEAD rule on a broad universe with a NEW surprise source (Nasdaq
earnings history, m3_sue_broad.py data). Live rule: reaction-day gap >= 5% that holds, EPS surprise > 0, buy ~15:50 on the reaction
day, hold 40 trading days, 10% if strong (gap >= 10% or surprise >= 10%) else 5%. Proxy here (no open prices in the cache): reaction-day
close-to-close return >= 5% (the 'held gap'), surprise > 0, entry at the reaction-day close. Release time is not in the data, so the
rule is causal and sequential: if the release-date close-to-close move is >= 5% -> enter that close; else if the next day's move is
>= 5% -> enter the next close (after-hours reporters). Universe as m3_sue_broad (>= 5 estimates,
>= $5, >= $10M/day). Excess vs SPY over 40 days, cost 0.20% round trip, t clustered by month. Split by in-live-list vs other names,
and by period 2011-18 / 2019-26 / 2022-26.

| period   | group       |    n |   net_excess_40d_pct |     t |
|:---------|:------------|-----:|---------------------:|------:|
| 2011-18  | all         | 2766 |                 0.48 |  0.69 |
| 2011-18  | live list   |  966 |                 0.84 |  2.02 |
| 2011-18  | other names | 1800 |                 0.29 | -0.61 |
| 2011-18  | strong      | 1801 |                 0.73 |  1.24 |
| 2011-18  | weak        |  965 |                 0.02 | -0.9  |
| 2019-26  | all         | 4737 |                -0.53 | -1.83 |
| 2019-26  | live list   | 1491 |                -0.07 | -0.83 |
| 2019-26  | other names | 3246 |                -0.74 | -1.76 |
| 2019-26  | strong      | 3490 |                -0.25 | -0.93 |
| 2019-26  | weak        | 1247 |                -1.31 | -3.3  |
| 2022-26  | all         | 3274 |                -0.61 | -2.13 |
| 2022-26  | live list   | 1012 |                -0.27 | -1.03 |
| 2022-26  | other names | 2262 |                -0.77 | -2.06 |
| 2022-26  | strong      | 2414 |                -0.36 | -1.23 |
| 2022-26  | weak        |  860 |                -1.32 | -2.89 |

## per year (net %, n)

|    d |   mean |   count |
|-----:|-------:|--------:|
| 2010 |   2.29 |     152 |
| 2011 |  -0.52 |     318 |
| 2012 |  -0.69 |     331 |
| 2013 |   1.01 |     284 |
| 2014 |  -0.54 |     298 |
| 2015 |   0.78 |     321 |
| 2016 |   1.74 |     385 |
| 2017 |   1.08 |     360 |
| 2018 |   0.63 |     469 |
| 2019 |  -1.64 |     515 |
| 2020 |   2.67 |     511 |
| 2021 |  -2.33 |     437 |
| 2022 |   0.36 |     586 |
| 2023 |  -0.82 |     634 |
| 2024 |  -2.42 |     751 |
| 2025 |   0.88 |     731 |
| 2026 |  -0.92 |     572 |

## Live list by strength (descriptive, added after the first look)

| period   | group       |   n |   net_excess_40d_pct |     t |
|:---------|:------------|----:|---------------------:|------:|
| 2011-18  | live strong | 563 |                 1.07 |  2.5  |
| 2011-18  | live weak   | 403 |                 0.52 |  0.45 |
| 2019-26  | live strong | 924 |                 0.7  |  0.49 |
| 2019-26  | live weak   | 567 |                -1.32 | -3.63 |
| 2022-26  | live strong | 624 |                 0.47 | -0.33 |
| 2022-26  | live weak   | 388 |                -1.45 | -3.15 |

Verdict: the live PEAD rule on independent data (Nasdaq surprises, causal close-to-close proxy) earned +0.84%/trade net on the live list in
2011-18 (t 2.0) but -0.07% since 2019 (t -0.8) and -0.27% in 2022-26; other names worse. WEAK events (move 5-10% and surprise < 10%) on
the live list: +0.52% (2011-18, t 0.5) -> -1.32% (2019-26, t -3.6) and -1.45% (2022-26, t -3.2); strong +1.07 / +0.70 / +0.47%.
ACTION (paper): pead w_weak 0.05 -> 0 (strong events only, like peadw) in research/brute/live_tomorrow.json; tests updated
(test_pead_wide guards it). Expectation for PEAD stays ~0 to slightly positive; drop rules in the scorecard unchanged.

CORRECTION (same run, m3_peadw_broad.md): "live list" above = pead + peadw names (both sleeves are kind pead). Split: pead names weak
-0.60%/trade since 2019 (t -0.9), 2022-26 -1.13%; strong +1.67% (t 0.8). peadw names weak -1.64% (t -4.2, already not traded).
The change w_weak -> 0 stands (weak <= 0 in both lists since 2019, strong > weak in all periods) but the evidence for the pead names alone is weak.

UPDATE (N16, same day): the ACTION above was REVERTED. With the engine's own data (Yahoo + real open gaps, pead_yahoo_groups.md) the pead
names' weak events were +1.70%/trade since 2019. The close-to-close proxy on Nasdaq data mislabels events (no release time, no open gap).
Use this file only for the broad-universe picture, not for live-rule decisions.
