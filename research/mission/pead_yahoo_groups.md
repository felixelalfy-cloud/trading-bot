# PEAD groups with the engine data source (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): live PEAD rule with the ENGINE's own data source (Yahoo surprises + real opens) on pead + peadw names,
2014-26 (Yahoo gives ~40 quarters). Rule: reaction day (pead.reaction_day), gap = open / prev close - 1 >= 5%, held = close >= open,
surprise > 0, entry at the close, 40 trading days, excess vs SPY, 0.20% round trip, t clustered by month. Groups: A gap >= 10%;
B gap 5-10% & surprise >= 10% (strong by surprise only); W gap 5-10% & surprise < 10% (weak, now off). Pre-registration for the
forward check: if A >> B again, 'strong = gap >= 10%' is the candidate rule.

Yahoo rows: 16493, trades: 814

| period   | list   | group            |   n |   net_pct |   median_pct |     t |
|:---------|:-------|:-----------------|----:|----------:|-------------:|------:|
| 2014-18  | pead   | A gap>=10%       |  13 |      7.72 |         0.58 |  1.81 |
| 2014-18  | pead   | B gap5-10 sp>=10 |  35 |      4.22 |         2.48 |  1.94 |
| 2014-18  | pead   | W weak           |  36 |      0.65 |        -0.29 |  0.34 |
| 2014-18  | peadw  | A gap>=10%       |  38 |      2.4  |         4.77 |  0.88 |
| 2014-18  | peadw  | B gap5-10 sp>=10 |  65 |      3.31 |         1.88 |  2.31 |
| 2014-18  | peadw  | W weak           |  42 |      0.16 |         0.38 |  0.4  |
| 2014-18  | both   | A gap>=10%       |  51 |      3.75 |         4.21 |  1.53 |
| 2014-18  | both   | B gap5-10 sp>=10 | 100 |      3.63 |         2.26 |  3.32 |
| 2014-18  | both   | W weak           |  78 |      0.38 |         0.04 |  0.45 |
| 2019-26  | pead   | A gap>=10%       |  39 |      5.02 |         1.9  |  1.65 |
| 2019-26  | pead   | B gap5-10 sp>=10 |  70 |      1.43 |         1.74 |  0.79 |
| 2019-26  | pead   | W weak           |  53 |      1.7  |         1.26 |  1    |
| 2019-26  | peadw  | A gap>=10%       | 135 |      1.55 |         0.44 | -0.51 |
| 2019-26  | peadw  | B gap5-10 sp>=10 | 152 |      0.32 |         0.26 |  1.05 |
| 2019-26  | peadw  | W weak           | 136 |     -1.84 |        -2    | -1.78 |
| 2019-26  | both   | A gap>=10%       | 174 |      2.33 |         0.66 |  0.62 |
| 2019-26  | both   | B gap5-10 sp>=10 | 222 |      0.67 |         0.53 |  1.39 |
| 2019-26  | both   | W weak           | 189 |     -0.84 |        -1.1  | -0.95 |
| 2022-26  | pead   | A gap>=10%       |  29 |      5.61 |         1.89 |  1.57 |
| 2022-26  | pead   | B gap5-10 sp>=10 |  43 |      2.05 |         1.54 |  0.01 |
| 2022-26  | pead   | W weak           |  32 |      1.38 |        -0.1  |  0.65 |
| 2022-26  | peadw  | A gap>=10%       |  98 |     -0    |        -0.28 | -1.31 |
| 2022-26  | peadw  | B gap5-10 sp>=10 |  94 |     -0.42 |        -0.52 |  0.23 |
| 2022-26  | peadw  | W weak           |  98 |     -1.94 |        -1.69 | -1.79 |
| 2022-26  | both   | A gap>=10%       | 127 |      1.28 |         0.07 | -0.81 |
| 2022-26  | both   | B gap5-10 sp>=10 | 137 |      0.35 |         0.65 |  0.53 |
| 2022-26  | both   | W weak           | 130 |     -1.13 |        -1.37 | -1.11 |

Verdict: REVERT of N9. With the engine's own source (Yahoo surprise, real open gap, close >= open) the pead names' WEAK events earned
+0.65% (2014-18), +1.70% (2019-26, t 1.0), +1.38% (2022-26) per 40-day trade net - positive, unlike the Nasdaq close-to-close proxy
(-0.6%). The peadw names' weak events are negative (-1.8%, t -1.8) but peadw already trades strong only. Evidence for the pead names is
mixed -> w_weak back to 0.05 (rule unchanged). Gap >= 10% (A) leads on the pead names in every period (+7.7 / +5.0 / +5.6%, t 1.6-1.8,
small n); on peadw names A is ~0 since 2019. Candidate for a forward check only: 'strong = gap >= 10%'.
