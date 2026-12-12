| window   | asset   | years   |   n |   mean_pct |     t |   hit |
|:---------|:--------|:--------|----:|-----------:|------:|------:|
| SANTA    | SPY     | to 2009 |  17 |       1.24 |  1.73 |    71 |
| SANTA    | SPY     | 2010-25 |  16 |       0.35 |  0.99 |    69 |
| SANTA    | QQQ     | to 2009 |  11 |       2.19 |  1.69 |    73 |
| SANTA    | QQQ     | 2010-25 |  16 |       0.09 |  0.2  |    50 |
| SANTA    | IWM     | to 2009 |  10 |       1.62 |  1.22 |    80 |
| SANTA    | IWM     | 2010-25 |  16 |       0.13 |  0.28 |    56 |
| SANTA    | IWM-SPY | to 2009 |  10 |      -0.16 | -0.34 |    60 |
| SANTA    | IWM-SPY | 2010-25 |  16 |      -0.22 | -0.66 |    44 |
| MIDDEC   | SPY     | to 2009 |  17 |       1.45 |  1.52 |    65 |
| MIDDEC   | SPY     | 2010-25 |  16 |       1.79 |  2.23 |    81 |
| MIDDEC   | QQQ     | to 2009 |  11 |       2.07 |  0.96 |    64 |
| MIDDEC   | QQQ     | 2010-25 |  16 |       1.46 |  1.38 |    69 |
| MIDDEC   | IWM     | to 2009 |  10 |       1.38 |  0.99 |    70 |
| MIDDEC   | IWM     | 2010-25 |  16 |       2.69 |  2.14 |    81 |
| MIDDEC   | IWM-SPY | to 2009 |  10 |       1.12 |  1.29 |    60 |
| MIDDEC   | IWM-SPY | 2010-25 |  16 |       0.89 |  1.3  |    69 |

baseline SPY any 7 trading days: 0.32%; any 21 days: 0.95%

Verdict (12 Dec 2026, worker): FAIL / too small. t is vs zero, not vs a normal month: SPY mid-Dec -> mid-Jan +1.45% / +1.79% vs +0.95% for
any 21 days (excess ~+0.5..0.8%, ~1 trade/yr, not significant). Santa window faded after 2009 (SPY +0.35%, QQQ +0.09%).
Small-cap January effect (IWM-SPY) t 1.3 both halves - weak. No action for the paper engine or IBKR.
