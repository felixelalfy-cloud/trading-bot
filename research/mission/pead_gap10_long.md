# PEAD: big gap vs big surprise vs weak, long history (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): which part of 'strong' carries PEAD? Long history from the original research files
(pead_events.csv = live 107 names, pead_events_wide.csv = 239 peadw names; Yahoo surprises, gap in %, held flag, x40 = 40-day excess %).
Live rule events: gap >= 5, held, surprise > 0. Groups: A gap >= 10; B gap 5-10 & surprise >= 10; W gap 5-10 & surprise < 10.
Per period 2004-12 / 2013-19 / 2020-26, mean x40 (gross), t clustered by month.

| list   | period   | group            |   n |   x40_pct |   median |     t |
|:-------|:---------|:-----------------|----:|----------:|---------:|------:|
| pead   | 2004-12  | A gap>=10        |  39 |      5.43 |     2.99 |  2.66 |
| pead   | 2004-12  | B gap5-10 sp>=10 |  75 |      2.35 |     1.82 |  1.8  |
| pead   | 2004-12  | W weak           |  36 |      1.3  |     3.1  |  0.64 |
| pead   | 2013-19  | A gap>=10        |  23 |      7.84 |     3.47 |  2.45 |
| pead   | 2013-19  | B gap5-10 sp>=10 |  54 |      3.02 |     1.42 |  2.03 |
| pead   | 2013-19  | W weak           |  57 |      1.57 |     1.54 |  1.12 |
| pead   | 2020-26  | A gap>=10        |  35 |      5.44 |     2.1  |  1.7  |
| pead   | 2020-26  | B gap5-10 sp>=10 |  58 |      1.52 |     2.14 |  0.37 |
| pead   | 2020-26  | W weak           |  40 |      1.59 |     1.4  |  0.89 |
| peadw  | 2004-12  | A gap>=10        |  77 |      2.76 |     4.03 |  2.77 |
| peadw  | 2004-12  | B gap5-10 sp>=10 | 178 |      2.19 |     1.82 |  2.07 |
| peadw  | 2004-12  | W weak           | 114 |      2.44 |     1.85 |  2.06 |
| peadw  | 2013-19  | A gap>=10        |  63 |      1.66 |     2.51 |  0.74 |
| peadw  | 2013-19  | B gap5-10 sp>=10 | 112 |      1.91 |     0.46 |  2.12 |
| peadw  | 2013-19  | W weak           |  91 |     -0.81 |    -0.64 | -0.93 |
| peadw  | 2020-26  | A gap>=10        | 125 |      1.98 |     0.64 | -0.22 |
| peadw  | 2020-26  | B gap5-10 sp>=10 | 131 |      0.53 |     0.95 |  1.25 |
| peadw  | 2020-26  | W weak           | 111 |     -1.34 |    -1.06 | -1.27 |

Verdict: no rule change. Gap >= 10% is the best group on the pead names in all three periods (+5.4 / +7.8 / +5.4% per 40 days, t 2.7 / 2.5
/ 1.7), but on the never-used peadw names it is not better than B. Weak events stay positive on the pead names (+1.3..1.6%) and turn
negative on peadw since 2013 (-0.8 / -1.3%, already untraded there). Current tilt (10% strong / 5% weak on pead, strong-only on peadw)
matches the evidence; 'strong = gap >= 10% only' would rest on in-sample names -> forward-check only (scorecard lists gap per trade).
