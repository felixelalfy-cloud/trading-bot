# FOMC window (day -1 and 0) in GLD / TLT / UUP

| sym | period | n | FOMC 2d % | all 2d % | diff | t |
|---|---|---|---|---|---|---|
| GLD | 2005-2015 | 88 | +0.225 | +0.076 | +0.148 | 0.78 |
| GLD | 2016-2026 | 87 | +0.277 | +0.099 | +0.178 | 1.15 |
| TLT | 2005-2015 | 88 | +0.157 | +0.060 | +0.097 | 0.69 |
| TLT | 2016-2026 | 87 | +0.382 | +0.003 | +0.379 | 3.54 |
| UUP | 2005-2015 | 71 | -0.248 | +0.007 | -0.255 | -2.14 |
| UUP | 2016-2026 | 87 | -0.066 | +0.027 | -0.093 | -1.40 |

## Unseen assets (signs predicted before looking: all +), and the GLD+TLT basket

| sym | period | n | diff vs all 2d % | t |
|---|---|---|---|---|
| IEF | 2005-2015 | 88 | +0.102 | 1.32 |
| IEF | 2016-2026 | 87 | +0.174 | 3.03 |
| SLV | 2005-2015 | 78 | +0.403 | 1.25 |
| SLV | 2016-2026 | 87 | +0.405 | 1.52 |
| FXE | 2005-2015 | 80 | +0.326 | 2.49 |
| FXE | 2016-2026 | 87 | +0.067 | 0.94 |
| FXY | 2005-2015 | 71 | -0.089 | -0.75 |
| FXY | 2016-2026 | 87 | +0.111 | 1.29 |
| GLD+TLT basket net of 0.06% | 2005-2015 | 88 | +0.131 per event | 0.99 | years up 7/11, +1.05%/yr on the sleeve |
| GLD+TLT basket net of 0.06% | 2016-2026 | 87 | +0.269 per event | 2.48 | years up 7/11, +2.13%/yr on the sleeve |

VERDICT: WATCH (near miss). Safe assets rise / dollar falls into FOMC decisions: signs as predicted in 7 of 8 unseen-asset checks
(IEF, SLV, FXE, FXY), but the GLD+TLT basket after costs is t 0.99 (2005-15) / 2.48 (2016-26), ~+1-2%/yr on the sleeve -> below the
pass rule (unseen t >= 2). Frozen as 'fomc_safe' in tools/watch_shadow.py (2027 FOMC dates from the Fed calendar) for a clean 2027
out-of-sample record; judge ~end 2027 (8 meetings/yr).

Note: earlier m3_fomc_bonds.md (FOMC day only) was WEAK; this 2-day window is a variant -> treat as data-mined until the 2027 forward record.
