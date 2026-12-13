# M4 band false-alarm rate in high volatility (13 Dec 2026)

M4 drawdown band vs today's high volatility (13 Dec 2026, worker). The mid-March 2027 rule stops/reviews the paper core
(MRD + ROT, core_shadow) if its drawdown breaks a band set from an unseen-period bootstrap: 3 months -12.5%. Now QQQ 21-day vol
is ~41-48%. Question: how often did the core break -12.5% within 3 months when it STARTED in a high-vol state (QQQ 21d vol
> 35%), vs all starts? If the false-alarm rate is high in high vol, the band must be read with that in mind (rule unchanged).

2001-2026, starts every 5 days, 63-day horizon:

| group          |   n_starts |   p_dd_below_12_5 |   median_dd |   p10_dd |   median_3m_ret |
|:---------------|-----------:|------------------:|------------:|---------:|----------------:|
| all starts     |       1293 |               8   |        -5.2 |    -11.6 |             4.1 |
| QQQ vol > 35%  |        154 |              31.8 |        -9.6 |    -19.1 |             4   |
| QQQ vol 25-35% |        171 |              10.5 |        -5.6 |    -13.5 |             5.7 |
| QQQ vol < 25%  |        968 |               3.7 |        -4.8 |     -8.8 |             4   |

Core day-to-day risk and edge by volatility state (2001-26):

| state         |   days |   core_daily_sd_pct |   core_worst_day_pct |   core_sharpe |   mrd_sharpe |
|:--------------|-------:|--------------------:|---------------------:|--------------:|-------------:|
| QQQ vol > 35% |    781 |                1.83 |                 -7.8 |          1.25 |         1.19 |
| 25-35%        |    907 |                1.4  |                 -7.9 |          0.76 |         1.33 |
| < 25%         |   4836 |                0.83 |                 -6.4 |          1.22 |         1.16 |
