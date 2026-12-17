# Aggregate CEF discount as sentiment signal (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): aggregate closed-end fund discount as a SENTIMENT signal (Lee-Shleifer-Thaler 1991), new data from
m3_cef_discount.py. Index S = cross-sectional median of each fund's discount minus its own 252d mean (equity + all CEFs), known
at t-1. Pre-registered tests: (1) next-21-day SPY / QQQ excess return by S tercile (thresholds from the trailing 3 years only);
(2) predictive regression of next-month QQQ return on month-end S (Newey-West-ish via non-overlapping months);
(3) MRD booster: next-day QQQ return on MRD-type dip days (RSI2<20 or IBS<0.3, close>SMA200) split by S < 0 vs >= 0.
Periods 2006-15 / 2016-26.

## Forward 21d returns by S tercile + monthly slope

| asset   | period   |   fear_21d |   mid_21d |   greed_21d |   n_fear |   slope |   slope_t |
|:--------|:---------|-----------:|----------:|------------:|---------:|--------:|----------:|
| SPY     | 2006-15  |       0.31 |      0.84 |        0.74 |      857 |   0.45  |      2.74 |
| SPY     | 2016-26  |       1.81 |      0.92 |        1.08 |      851 |  -0.252 |     -1.16 |
| QQQ     | 2006-15  |       0.76 |      0.96 |        1.32 |      857 |   0.463 |      2.32 |
| QQQ     | 2016-26  |       2.2  |      1.32 |        1.42 |      851 |  -0.251 |     -0.92 |

## MRD-type dip days split by S

| period   | split                            |   n |   next_bp |    t |
|:---------|:---------------------------------|----:|----------:|-----:|
| 2006-15  | S<0 (discounts wider than usual) | 309 |       6.5 | 0.96 |
| 2006-15  | S>=0                             | 299 |       6.8 | 1.07 |
| 2016-26  | S<0 (discounts wider than usual) | 291 |      25.2 | 3.06 |
| 2016-26  | S>=0                             | 393 |      16.5 | 2.92 |

Verdict: FAIL. Signal flips sign: 2006-15 narrow discounts (greed) -> higher returns (slope +0.45, t 2.7), 2016-26 wide discounts (fear)
-> higher (slope -0.25, t -1.2). MRD dip days: no split in 2006-15 (6.5 vs 6.8 bp), 25 vs 17 bp in 2016-26 (the MRD fit period). No gate.
