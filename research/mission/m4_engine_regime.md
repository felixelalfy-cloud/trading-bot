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

Read: today's regime (CPI > 3% and a flat Fed balance sheet) has been the engine's worst: ~2 years of days spread over 9 episodes, +5.9%/yr, Sharpe 0.28, monthly p10 -3.7% / median +0.5%. 2026 itself (133 days in this regime) -7.0%. So a weak start of the forward test in early 2027 would NOT by itself mean the engine is broken; judge it against this regime line, not the 1.4 all-period Sharpe. Few episodes -> treat as a rough guide.
