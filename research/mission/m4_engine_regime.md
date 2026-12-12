# Engine core by macro regime (12 Dec 2026, worker) - M4 yardstick

Core = MRD + 0.5 ROT + 0.5 tme + 0.5 auct short (no PEAD), TLT/GLD proxies, 0.03%/side. 2016-26 MRD is fit period.

| regime                       |   days |   ret_pct_yr |   sharpe |   month_p10_pct |   month_median_pct |   month_p90_pct |
|:-----------------------------|-------:|-------------:|---------:|----------------:|-------------------:|----------------:|
| all 2006-26                  |   5269 |         24.2 |     1.42 |            -2.3 |                1.5 |             6.4 |
| CPI > 3%                     |   1707 |         21   |     1.08 |            -3.5 |                1.1 |             6.5 |
| Fed BS flat                  |   1627 |         15.1 |     0.95 |            -2.6 |                0.8 |             4.4 |
| CPI > 3% AND BS flat (today) |    514 |          5.9 |     0.28 |            -3.7 |                0.5 |             4.3 |
| CPI <= 3%                    |   3562 |         25.7 |     1.65 |            -1.6 |                1.8 |             5.9 |

Today-regime days by year: {2006: 111, 2007: 11, 2008: 63, 2011: 35, 2012: 10, 2022: 91, 2023: 34, 2025: 26, 2026: 133}
Today-regime return by year (%): {2006: 7.1, 2007: -0.1, 2008: 14.1, 2011: -10.6, 2012: 0.9, 2022: -6.0, 2023: 10.9, 2025: 0.7, 2026: -7.0}

Per sleeve (annualized % of the account / Sharpe):
| sleeve   | sample       |   ret_pct_yr |   sharpe |
|:---------|:-------------|-------------:|---------:|
| MRD      | all          |         16   |     1.08 |
| MRD      | today regime |          0.1 |     0.01 |
| ROT 0.5  | all          |          4.6 |     0.57 |
| ROT 0.5  | today regime |          3.3 |     0.33 |
| tme 0.5  | all          |          1.9 |     0.73 |
| tme 0.5  | today regime |          1.1 |     0.37 |
| auct 0.5 | all          |          1.7 |     0.46 |
| auct 0.5 | today regime |          1.3 |     0.43 |

Read: today's regime (CPI > 3% and a flat Fed balance sheet) has been the engine's worst: ~2 years of days spread over 9 episodes, +5.9%/yr, Sharpe 0.28, monthly p10 -3.7% / median +0.5%. 2026 itself (133 days in this regime) -7.0%. Per sleeve the weak part is MRD (Sharpe ~0.0 in this regime vs 1.08 overall); the bond sleeves stay positive (tme 0.37, auct 0.43, ROT 0.33). A weak early-2027 forward test would NOT by itself mean the engine is broken; judge it against this regime line. Few episodes -> rough guide only. No rule change (a regime switch-off of MRD was not set in advance and would be fit on ~9 episodes).
