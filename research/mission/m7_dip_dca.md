# Dip-timed savings buys vs fixed day (12 Dec 2026, worker)

Gain = extra shares per euro vs buying on the first trading day of the block (positive = cheaper). 'open' = buy at the next day's open after the US-close signal (what Felix can do on Xetra).

|   block_months | period    | exec   |   n |   mean_bp |   median_bp |     t |   win_pct |
|---------------:|:----------|:-------|----:|----------:|------------:|------:|----------:|
|              1 | 1999-2004 | close  |  70 |      10.6 |         0   |  0.28 |        37 |
|              1 | 1999-2004 | open   |  70 |       2.7 |       -13.8 |  0.07 |        47 |
|              1 | 2005-2015 | close  | 132 |       3.8 |         0   |  0.27 |        36 |
|              1 | 2005-2015 | open   | 132 |       1.6 |         5.2 |  0.11 |        54 |
|              1 | 2016-2026 | close  | 132 |      -6.6 |         0   | -0.37 |        37 |
|              1 | 2016-2026 | open   | 132 |      -5.5 |         2.1 | -0.29 |        51 |
|              2 | 1999-2004 | close  |  35 |      50.4 |         0   |  1.08 |        46 |
|              2 | 1999-2004 | open   |  35 |      42.3 |        -4   |  0.88 |        49 |
|              2 | 2005-2015 | close  |  66 |     -16.1 |         0   | -0.62 |        36 |
|              2 | 2005-2015 | open   |  66 |     -17.7 |        13.6 | -0.66 |        55 |
|              2 | 2016-2026 | close  |  66 |      -8   |         0   | -0.34 |        35 |
|              2 | 2016-2026 | open   |  66 |     -16.2 |         5   | -0.66 |        53 |
|              3 | 1999-2004 | close  |  24 |     -31.6 |         0   | -0.46 |        25 |
|              3 | 1999-2004 | open   |  24 |     -35.5 |       -58.2 | -0.49 |        42 |
|              3 | 2005-2015 | close  |  44 |     -12.5 |         0   | -0.38 |        32 |
|              3 | 2005-2015 | open   |  44 |     -12.6 |        16.4 | -0.39 |        55 |
|              3 | 2016-2026 | close  |  44 |     -33.7 |         0   | -0.95 |        30 |
|              3 | 2016-2026 | open   |  44 |     -44   |       -33.6 | -1.09 |        43 |
## Verdict: NO GAIN
- Waiting for a dip day inside the month / 2 / 3 months: -44..+50 bp, all |t| <= 1.1, mostly negative since 2005 (waiting loses the drift). Felix: buy savings on a fixed day, no timing.
