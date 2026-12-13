# fomc_safe on unseen 1994-2004

| series | n | FOMC 2d change | all 2d change | diff | t | predicted sign |
|---|---|---|---|---|---|---|
| DGS10 (bp) | 89 | -1.146 | -0.120 | -1.026 | -1.28 | - OK |
| DGS30 (bp) | 89 | -1.348 | -0.108 | -1.240 | -1.83 | - OK |
| dollar DTWEXB (%) | 80 | -0.022 | +0.011 | -0.033 | -0.92 | - OK |
| gold GC=F (%) | 36 | -0.018 | +0.085 | -0.103 | -0.63 | + WRONG |

VERDICT: bond leg supported with the right sign in the unseen era (30y yield -1.2 bp vs normal, t -1.8; 10y t -1.3), dollar sign right
(t -0.9), gold sign wrong (only 36 meetings, t -0.6). Bond part now has the right sign in 1994-2004, 2005-15, 2016-26 but t >= 2 only
in 2016-26 -> stays WATCH (fomc_safe shadow unchanged; judge the TLT part separately in 2027).
