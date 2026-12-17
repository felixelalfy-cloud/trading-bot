# Bitcoin weekend move -> QQQ Monday (17 Dec 2026, run K)

(Mon open -> Mon close, tradable after seeing the weekend; and Mon close -> Tue close, fits the 15:50 engine)? Rule fixed: sign of
BTC Sat+Sun return, and top/bottom quintile. Halves 2015-20 / 2021-26. Pass = |t| >= 2 same sign both halves.

| period   | target   |   n |   corr |     t |   top_q_bp |   bottom_q_bp |
|:---------|:---------|----:|-------:|------:|-----------:|--------------:|
| 2015-20  | mon_oc   | 284 | -0.009 | -0.15 |       13.3 |          20.4 |
| 2015-20  | tue      | 284 | -0.027 | -0.45 |        8.7 |          30.1 |
| 2021-26  | mon_oc   | 279 | -0.091 | -1.51 |        4.2 |          17.3 |
| 2021-26  | tue      | 279 | -0.005 | -0.09 |        9.6 |          24.5 |

Verdict: FAIL. All |t| <= 1.5 (best: Monday open->close after big BTC weekends -0.09 corr, 2021-26 only).
