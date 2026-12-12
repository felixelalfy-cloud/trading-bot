# Time out-of-sample regime check on the S&P 500 index 1966-2005 (12 Dec 2026, worker) - no support / not testable

share of days with H > L: 1.0
| per       | regime               |   days_in |   sharpe_in |   sharpe_out |
|:----------|:---------------------|----------:|------------:|-------------:|
| 1966-85   | CPI > 3% & base flat |      1177 |       -2.13 |        -1.79 |
| 1966-85   | CPI > 3%             |      4471 |       -1.83 |        -2.31 |
| 1966-85   | base flat            |      1307 |       -2.05 |        -1.81 |
| 1986-2005 | CPI > 3% & base flat |       740 |        0.01 |        -0.11 |
| 1986-2005 | CPI > 3%             |      2320 |       -0.35 |         0.16 |
| 1986-2005 | base flat            |      1419 |        0.27 |        -0.2  |

Read: the dip-buy rule itself does not work on the S&P index before ~2000 (1966-85 Sharpe about -2: index-level returns were positively autocorrelated - stale prices -, so buying dips lost; 1986-2005 ~0). Inside vs outside the regime: 1986-2005 0.01 vs -0.11 (no support). So the 'weak MRD in high CPI + flat balance sheet' reading has NO time out-of-sample support; it rests on 2006-26 only (cross-asset, m4_regime_other_etfs.md). Keep it as an expectation, never a gate.
