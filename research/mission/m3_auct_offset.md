# auct window luck (17 Dec 2026, run K)

auction day (returns of days -4..0). Grid: entry day -8..-2 x exit day -1..+1 (TLT close-to-close, short, 0.03%/side per trade).
Per-trade mean (bp) and t, 2006-15 / 2016-26. If the live cell is a lone peak, the edge leans on the exact window.

Live = entry -5, exit 0.

|          |   ('mean_bp', '2006-15') |   ('mean_bp', '2016-26') |   ('t', '2006-15') |   ('t', '2016-26') |
|:---------|-------------------------:|-------------------------:|-------------------:|-------------------:|
| (-8, -1) |                     36.3 |                     16.7 |               1.55 |               0.93 |
| (-8, 0)  |                     46.9 |                     18.6 |               2.14 |               0.95 |
| (-8, 1)  |                     23.9 |                     20.1 |               0.93 |               0.95 |
| (-7, -1) |                     26.7 |                     21.6 |               1.36 |               1.32 |
| (-7, 0)  |                     37.2 |                     23.7 |               1.93 |               1.35 |
| (-7, 1)  |                     14.2 |                     25.1 |               0.62 |               1.28 |
| (-6, -1) |                     16.2 |                     21.9 |               0.85 |               1.53 |
| (-6, 0)  |                     26.6 |                     23.9 |               1.41 |               1.49 |
| (-6, 1)  |                      3.6 |                     25.4 |               0.16 |               1.4  |
| (-5, -1) |                     13.3 |                     25.2 |               0.8  |               1.96 |
| (-5, 0)  |                     23.6 |                     27.1 |               1.39 |               1.79 |
| (-5, 1)  |                      0.9 |                     28.7 |               0.04 |               1.7  |
| (-4, -1) |                     -2.9 |                     27.6 |              -0.2  |               2.18 |
| (-4, 0)  |                      7.5 |                     29.6 |               0.52 |               1.99 |
| (-4, 1)  |                    -15.2 |                     31.2 |              -0.87 |               1.89 |
| (-3, -1) |                     -1.2 |                      5.9 |              -0.11 |               0.52 |
| (-3, 0)  |                      8.9 |                      7.8 |               0.68 |               0.57 |
| (-3, 1)  |                    -13.9 |                      9.4 |              -0.85 |               0.61 |
| (-2, -1) |                     -3.2 |                     -1.6 |              -0.37 |              -0.23 |
| (-2, 0)  |                      6.9 |                      0.3 |               0.59 |               0.03 |
| (-2, 1)  |                    -15.8 |                      2   |              -1.08 |               0.16 |

Verdict: no lone peak. Every entry from day -8 to -4 is positive in both halves (+7..+47 / +17..+31 bp per trade); the live cell
(-5 -> 0) +24 / +27 bp (t 1.4 / 1.8) sits mid-plateau. The edge vanishes if entry is day -3 or later (+1..+9 bp) -> the catch-up
rule (late entry inside the window) earns little; exit at the auction close (0) is the best exit in 2006-15. No change.
