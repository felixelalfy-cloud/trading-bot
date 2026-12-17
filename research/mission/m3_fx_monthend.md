# FX month-end hedge-rebalancing flow (17 Dec 2026, run K)

if US stocks beat foreign stocks during the month, hedges must be topped up = SELL USD into the month-end fix (and vice versa).
Rule fixed in advance: at the close of the 4th-last trading day (same clock as tme), signal = SPY month-to-date return minus EFA
month-to-date return (USD). If > 0 -> long FXE (euro up / USD down) to the last trading day's close; if < 0 -> short FXE.
Also UUP (USD index fund, sign flipped) and EURUSD=X. Cost 0.10% round trip (FXE/UUP are thinner than SPY).
Pass = t >= 2 and Sharpe >= 0.8 in both 2006-15 and 2016-26 (stand-alone sleeve).

Per window (day -4 close -> last day close), after 0.10% cost. sharpe_ann = window mean/sd x sqrt(12).

| asset                 | period   |   n |   mean_bp |   hit |      t |   sharpe_ann |
|:----------------------|:---------|----:|----------:|------:|-------:|-------------:|
| FXE                   | 2003-05  |   1 |     nan   |   nan | nan    |       nan    |
| FXE |rel|>median      | 2003-05  |   1 |     nan   |   nan | nan    |       nan    |
| FXE                   | 2006-15  | 120 |     -17.4 |    43 |  -1.82 |        -0.57 |
| FXE |rel|>median      | 2006-15  |  61 |     -15   |    44 |  -1.04 |        -0.46 |
| FXE                   | 2016-26  | 131 |      -3.9 |    47 |  -0.6  |        -0.18 |
| FXE |rel|>median      | 2016-26  |  67 |      -5.3 |    45 |  -0.56 |        -0.24 |
| UUP                   | 2003-05  |   0 |     nan   |   nan | nan    |       nan    |
| UUP |rel|>median      | 2003-05  |   0 |     nan   |   nan | nan    |       nan    |
| UUP                   | 2006-15  | 106 |     -16.4 |    40 |  -1.88 |        -0.63 |
| UUP |rel|>median      | 2006-15  |  55 |     -15.4 |    40 |  -1.24 |        -0.58 |
| UUP                   | 2016-26  | 131 |      -3.6 |    50 |  -0.6  |        -0.18 |
| UUP |rel|>median      | 2016-26  |  67 |      -5.4 |    46 |  -0.66 |        -0.28 |
| EURUSD=X              | 2003-05  |  25 |     -25.1 |    44 |  -1.55 |        -1.07 |
| EURUSD=X |rel|>median | 2003-05  |  10 |     -27.8 |    40 |  -1.12 |        -1.23 |
| EURUSD=X              | 2006-15  | 120 |     -16.5 |    42 |  -1.79 |        -0.57 |
| EURUSD=X |rel|>median | 2006-15  |  61 |     -15.1 |    46 |  -1.2  |        -0.53 |
| EURUSD=X              | 2016-26  | 131 |       1.5 |    50 |   0.22 |         0.07 |
| EURUSD=X |rel|>median | 2016-26  |  67 |      -1.8 |    45 |  -0.19 |        -0.08 |

Verdict: FAIL. Signal has the WRONG sign vs the hedge-flow story (t -1.8 in 2006-15, ~0 in 2016-26; EURUSD 2003-05 t -1.6).
Even the reversed sign would be gone after 2016 (|t| <= 0.6). Closed.
