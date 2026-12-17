# IPO long-run underperformance short (17 Dec 2026, run N)

17 Dec 2026 (worker, run N): IPO long-run underperformance (Ritter 1991) on the Nasdaq IPO calendar data (m3_ipo_lockup.py universe).
Pre-registered: each month-end hold equal weight all IPOs aged 6-36 months (with prices), measure basket minus IWM (monthly).
A SHORT sleeve earns -(basket-IWM) minus borrow 3%/yr minus 0.10%/side turnover. Pass = short Sharpe >= 0.8 and t >= 2 in both
2011-18 and 2019-26. Bias: IPOs missing on Yahoo are mostly delisted failures -> the basket looks BETTER than reality (against a short).

| period   |   months |   avg_names |   basket_yr |   iwm_yr |   short_net_yr |   short_sharpe |   short_t |   worst_month |
|:---------|---------:|------------:|------------:|---------:|---------------:|---------------:|----------:|--------------:|
| 2011-18  |       96 |          79 |        14.4 |      9.5 |           -8.2 |          -1.06 |     -2.99 |          -6.7 |
| 2019-26  |       96 |         157 |        16.1 |     11.9 |           -7.4 |          -0.51 |     -1.44 |         -12.2 |
| all      |      192 |         118 |        15.3 |     10.7 |           -7.8 |          -0.67 |     -2.68 |         -12.2 |

Short sleeve per year %: 2010:-3.2, 2011:3.7, 2012:-0.0, 2013:-5.3, 2014:-7.4, 2015:-12.1, 2016:5.6, 2017:-27.7, 2018:-22.4, 2019:-5.3, 2020:-41.5, 2021:20.3, 2022:30.5, 2023:-24.1, 2024:-11.3, 2025:-23.9, 2026:-4.1

Verdict: FAIL (and not testable cleanly). Surviving IPOs aged 6-36 months BEAT IWM by ~5%/yr, so the short loses -8%/yr (t -3.0 / -1.4).
Survivorship is large here (about half the IPOs have no Yahoo data, mostly failures), so the true basket is worse - but even a big haircut
leaves no proven short edge. Line closed.
