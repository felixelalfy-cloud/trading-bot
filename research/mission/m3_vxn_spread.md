# VXN/VIX ratio -> QQQ vs SPY (17 Dec 2026, run I)

Nasdaq-specific fear: VXN/VIX ratio -> QQQ minus SPY next 21 days (17 Dec 2026, run I). Idea: when Nasdaq implied vol is high
relative to S&P implied vol (tech-specific fear), tech is priced cheap and should beat the S&P (risk premium) -> could tilt option D /
MRD toward QQQ. Ratio z-score vs 252d, regression of non-overlapping 21d QQQ-SPY on z; also top/bottom quintile spread.
Periods 2002-13 / 2014-26. Pass = same sign, t >= 2 both.

| period   |   n |   beta_bp_per_z |     t |   top_q_bp |   bottom_q_bp |   diff_t |
|:---------|----:|----------------:|------:|-----------:|--------------:|---------:|
| 2002-13  | 144 |           -23.9 | -1.1  |       -3.8 |         -11.1 |     0.08 |
| 2014-26  | 155 |           -37.6 | -2.14 |       15.7 |          81.2 |    -1.26 |

now: ratio 1.28, z -0.55
