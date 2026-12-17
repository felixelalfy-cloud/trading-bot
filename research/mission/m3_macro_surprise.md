# US macro surprises (actual - consensus) (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): US macro SURPRISES (actual minus consensus) - NEW data: Nasdaq economic calendar (econ_us.csv, 2010-26).
Earlier tests used only release DATES (m3_macro_days*, m3_jobs_day). Pre-registered:
 growth events (+ = stronger economy): Nonfarm Payrolls, ADP Nonfarm Employment Change, ISM Manufacturing PMI, ISM Non-Manufacturing PMI,
   Retail Sales, Philadelphia Fed Manufacturing Index, NY Empire State Manufacturing Index, Durable Goods Orders, CB Consumer Confidence,
   Initial Jobless Claims (sign flipped), Unemployment Rate (sign flipped);
 inflation events (+ = hotter): CPI, Core CPI, PPI, Core PPI, Core PCE Price Index.
Surprise z = (actual - consensus) / expanding std of past surprises of the same event (>= 12 past obs; point-in-time). Daily scores
G (growth) and I (inflation) = sum of z of releases that day before 15:50 NY. Tests on event days, per period 2011-18 / 2019-26:
 (1) reaction check: close d-1 -> close d (sign should be: G+ -> QQQ up / TLT down);
 (2) DRIFT (what the 15:50 engine could trade): close d -> close d+1 and d -> d+5, regression on G and I, t-stats.
 (3) surprise-index momentum: month-end 30-day sum of G (and I) -> next-month QQQ and TLT return.
Pass for a sleeve = drift slope same sign and |t| >= 2 in BOTH periods, and a simple sign-trade Sharpe >= 0.8 after 0.03%/side.

usable releases: {'G': 913, 'I': 244}, per year: {2010: 41, 2011: 152, 2012: 179, 2013: 175, 2014: 109, 2015: 81, 2016: 68, 2017: 25, 2018: 64, 2019: 38, 2020: 38, 2021: 38, 2022: 50, 2023: 29, 2024: 16, 2025: 19, 2026: 35}

## Event-day regressions (bp per unit z)

| period   | asset   | horizon   |   n |   G_bp_per_z |   G_t |   I_bp_per_z |   I_t |
|:---------|:--------|:----------|----:|-------------:|------:|-------------:|------:|
| 2011-18  | QQQ     | react d   | 509 |          8.4 |  1.9  |         -4.9 | -0.65 |
| 2011-18  | QQQ     | drift d+1 | 509 |         -4.7 | -1.11 |          5.4 |  0.75 |
| 2011-18  | QQQ     | drift d+5 | 509 |         -2.2 | -0.23 |         24.7 |  1.49 |
| 2011-18  | TLT     | react d   | 509 |         -0.8 | -0.21 |          1.3 |  0.19 |
| 2011-18  | TLT     | drift d+1 | 509 |          0.8 |  0.23 |         -1.8 | -0.29 |
| 2011-18  | TLT     | drift d+5 | 509 |         -4.5 | -0.52 |         14.8 |  1.01 |
| 2019-26  | QQQ     | react d   | 159 |         15.5 |  1.9  |         -8   | -0.73 |
| 2019-26  | QQQ     | drift d+1 | 158 |         -8.8 | -1.04 |         -6.3 | -0.56 |
| 2019-26  | QQQ     | drift d+5 | 157 |        -21   | -1.28 |         -7.7 | -0.36 |
| 2019-26  | TLT     | react d   | 159 |        -15.6 | -2.38 |          0   |  0    |
| 2019-26  | TLT     | drift d+1 | 158 |         -3.8 | -0.66 |          0.1 |  0.01 |
| 2019-26  | TLT     | drift d+5 | 157 |          0.7 |  0.06 |          0.6 |  0.04 |

## 30-day surprise index -> next month (%)

| period   | asset   |   months |   G_pct_per_unit |   G_t |   I_pct_per_unit |   I_t |
|:---------|:--------|---------:|-----------------:|------:|-----------------:|------:|
| 2011-18  | QQQ     |       96 |            0.217 |  1.69 |            0.019 |  0.07 |
| 2011-18  | TLT     |       96 |           -0.105 | -0.93 |            0.224 |  0.98 |
| 2019-26  | QQQ     |       95 |           -0.401 | -1.08 |           -0.119 | -0.3  |
| 2019-26  | TLT     |       95 |            0.241 |  0.91 |            0.234 |  0.82 |

Verdict: FAIL (data caveat). Reaction check has the right sign (growth beat -> QQQ +8..16 bp/z, TLT -16 bp/z in 2019-26, t ~1.9-2.4), so the
surprises are real, but there is NO drift after the 15:50 decision: d+1 -5..-9 bp/z (t -1.0, slight reversal), d+5 mixed signs; the 30-day
surprise index flips sign between periods. Data caveat: the Nasdaq calendar is patchy (Nonfarm Payrolls mostly missing, fewer rows after
2016: 1,157 usable releases), so this is a weak test - but nothing hints at a tradable drift. Line closed.
