# CEF weekly discount sleeve with estimated spreads (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): CEF weekly discount sleeve with REAL-ish costs. Per fund, per day cost = half of the estimated
bid-ask spread (Abdi-Ranaldo 2017 close-high-low estimator, 63-day rolling mean, floor 0.03%) + 0.02% slippage. Also liquid-only:
point-in-time top half by 63d median dollar volume. Edge = cheap - EW (same universe, same cost model).

| variant                       | period   |   edge_cagr |   edge_sharpe |   edge_t |   cheap_cagr |   cheap_sharpe |   cheap_dd |   alpha_qqq |   alpha_t |   beta |
|:------------------------------|:---------|------------:|--------------:|---------:|-------------:|---------------:|-----------:|------------:|----------:|-------:|
| all funds, est. spread cost   | 2006-15  |        -4.1 |         -0.65 |    -2.05 |          3.5 |           0.27 |      -61.7 |        -3.7 |     -0.82 |   0.7  |
| all funds, est. spread cost   | 2016-26  |        -4.9 |         -0.96 |    -3.18 |          3   |           0.27 |      -42.7 |        -4.6 |     -1.32 |   0.46 |
| all funds, est. spread cost   | 2021-26  |        -3.5 |         -0.83 |    -2.03 |          2.7 |           0.29 |      -29.8 |        -2.1 |     -0.63 |   0.36 |
| liquid half, est. spread cost | 2006-15  |        -7.1 |         -0.9  |    -2.86 |         -1.4 |           0.06 |      -70.2 |        -9.2 |     -1.77 |   0.79 |
| liquid half, est. spread cost | 2016-26  |        -5.4 |         -0.87 |    -2.87 |          1.6 |           0.18 |      -48.1 |        -6.1 |     -1.59 |   0.47 |
| liquid half, est. spread cost | 2021-26  |        -3.3 |         -0.62 |    -1.5  |          1.6 |           0.19 |      -32.6 |        -3.3 |     -0.9  |   0.37 |
| all, share 33%                | 2006-15  |        -1.6 |         -0.3  |    -0.96 |          6.4 |           0.41 |      -57.3 |        -1   |     -0.24 |   0.69 |
| all, share 33%                | 2016-26  |        -2.6 |         -0.67 |    -2.22 |          5.5 |           0.42 |      -43   |        -2.2 |     -0.64 |   0.46 |
| all, share 33%                | 2021-26  |        -1.4 |         -0.4  |    -0.98 |          5   |           0.48 |      -24   |         0.1 |      0.02 |   0.36 |
| liquid, share 33%             | 2006-15  |        -3   |         -0.48 |    -1.52 |          3   |           0.24 |      -63.8 |        -4.9 |     -1.01 |   0.78 |
| liquid, share 33%             | 2016-26  |        -3.7 |         -0.81 |    -2.67 |          3.4 |           0.29 |      -47.7 |        -4.5 |     -1.19 |   0.48 |
| liquid, share 33%             | 2021-26  |        -2.7 |         -0.65 |    -1.59 |          2.2 |           0.24 |      -29.9 |        -2.8 |     -0.8  |   0.38 |

Verdict: FAIL. Estimated CEF spreads are ~0.5-0.6% (median full spread; this estimator runs high, but even half of it = 0.13%+/side kills
the edge, see m3_cef_robust.md). With fund-level spread costs the weekly edge is NEGATIVE in all periods (Sharpe -0.65 / -0.96), and the
liquid half is worse -> the 'edge' is mostly bid-ask bounce / reversal in illiquid funds. Not for the engine. CEF line closed.
