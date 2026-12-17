# Quad witching weeks (17 Dec 2026, run K)

Tests fixed in advance on SPY/QQQ/IWM: (a) week after (Fri close -> next Fri close), (b) witching week (prior Fri close -> witching
Fri close), vs all other weeks. Halves 2000-12 / 2013-26. Pass = same sign, |t| >= 2 in both halves (Welch t vs other weeks).
Context: 18 Dec 2026 is a quad-witching day (next week = Christmas week).

| sym   | window     | period   |   n |   mean_bp |   other_bp |     t |
|:------|:-----------|:---------|----:|----------:|-----------:|------:|
| IWM   | witch_week | 2000-12  |  52 |      24.9 |       19.9 |  0.11 |
| IWM   | week_after | 2000-12  |  52 |     -21.6 |       19.9 | -0.96 |
| IWM   | witch_week | 2013-26  |  56 |     -23.8 |       28.4 | -1.13 |
| IWM   | week_after | 2013-26  |  55 |       2.8 |       28.4 | -0.63 |
| QQQ   | witch_week | 2000-12  |  52 |     -61.5 |       11.1 | -1.25 |
| QQQ   | week_after | 2000-12  |  52 |     -14.6 |       11.1 | -0.62 |
| QQQ   | witch_week | 2013-26  |  56 |      25.4 |       38.9 | -0.31 |
| QQQ   | week_after | 2013-26  |  55 |      24.6 |       38.9 | -0.38 |
| SPY   | witch_week | 2000-12  |  52 |       8.2 |        9.3 | -0.03 |
| SPY   | week_after | 2000-12  |  52 |     -26.1 |        9.3 | -0.99 |
| SPY   | witch_week | 2013-26  |  56 |      -5.1 |       31.3 | -0.91 |
| SPY   | week_after | 2013-26  |  55 |      21.1 |       31.3 | -0.3  |

Verdict: FAIL. All |t| <= 1.25; 'week after' weak only in 2000-12 (t -0.6..-1.0), nothing since 2013. Closed.
