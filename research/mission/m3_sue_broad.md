# Earnings-surprise drift on a broad universe (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): classic earnings-surprise drift (SUE/PEAD without the gap rule) on a BROAD universe.
NEW data: Nasdaq earnings calendar history (earn_fetch.py -> /tmp/claude-0/earn, 2010-26: EPS, consensus, % surprise, # estimates).
Universe fixed in advance: releases with >= 5 analyst estimates, |consensus EPS| >= $0.05, price >= $5 and 20d median dollar volume
>= $10M at entry (point-in-time, from yfinance). Entry at the close of the trading day AFTER the release date (reaction day for
after-hours reports, one day late for pre-market ones = conservative); hold 60 trading days. Groups: BEAT sp >= +10%, MISS sp <= -10%,
INLINE otherwise. Returns in excess of SPY; t clustered by entry month. Long-short BEAT-MISS also shown. Cost 0.10%/side.
Pass for a paper sleeve = BEAT excess > 0 with t >= 2 in BOTH 2011-18 and 2019-26 (net of cost) and it adds to the live PEAD (overlap check).
Survivorship: symbols without Yahoo data (delisted) drop out -> MISS group looks better than reality.

| period   |     n |   BEAT_net% |   BEAT_t |   BEAT_n |   INLINE_net% |   INLINE_t |   INLINE_n |   MISS_net% |   MISS_t |   MISS_n |   BEAT-MISS% |   BM_t |
|:---------|------:|------------:|---------:|---------:|--------------:|-----------:|-----------:|------------:|---------:|---------:|-------------:|-------:|
| 2011-18  | 18810 |       -0.32 |    -0.4  |     5418 |         -0.1  |      -0.08 |      11514 |       -1.21 |    -0.2  |     1878 |        -0.04 |  -0.05 |
| 2019-26  | 24354 |       -0.07 |    -0.64 |     9440 |         -1.66 |      -2.61 |      12100 |       -1.88 |    -1.04 |     2814 |         1.02 |   0.89 |
| 2022-26  | 15981 |       -0.74 |    -0.86 |     5823 |         -1.75 |      -3.56 |       8306 |       -2.03 |    -1.96 |     1852 |         1.51 |   1.6  |

## 60-day excess by surprise decile (gross %)

|   q |   2011-18 |   2019-26 |
|----:|----------:|----------:|
|   1 |     -1.01 |     -1.63 |
|   2 |      0.07 |     -1.2  |
|   3 |      0.19 |     -1.53 |
|   4 |      0.06 |     -1.9  |
|   5 |      0.01 |     -1.46 |
|   6 |     -0.08 |     -1.49 |
|   7 |      0.35 |     -0.08 |
|   8 |     -0.02 |     -0.76 |
|   9 |     -0.09 |      0.54 |
|  10 |     -0.22 |      0.86 |

BEAT excess per year (gross %): 2010:2.16, 2011:-1.02, 2012:-0.08, 2013:1.65, 2014:-1.7, 2015:-1.63, 2016:1.71, 2017:1.04, 2018:-0.95, 2019:-2.19, 2020:5.56, 2021:-0.66, 2022:1.26, 2023:-2.34, 2024:-2.1, 2025:0.57, 2026:0.43

Verdict: FAIL. 44,175 releases with prices (2,400+ stocks, >= 5 estimates, >= $10M/day). 60-day excess vs SPY after 0.20% round trip:
BEAT -0.32% (2011-18) / -0.07% (2019-26); BEAT-MISS spread -0.04% (t -0.05) / +1.02% (t 0.9). Decile 10 minus decile 1: +0.8 / +2.5%,
not monotone in 2011-18. The classic surprise drift is gone in this broad, liquid universe - consistent with the live PEAD finding that
the gap + beat filter, not the surprise alone, carries what is left. Line closed (data stays in /tmp, too big for the repo).
