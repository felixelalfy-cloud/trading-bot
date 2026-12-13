# Option D started in high volatility (13 Dec 2026)

IBKR option D started in a high-volatility market (13 Dec 2026, worker): 3-month (63-day) outcomes of the option D
shadow rule (tools/optd_shadow.run, 1,000 EUR fees) by QQQ 21-day vol at the start, vs QQQ buy & hold. 2006-2026.

| start_state   |   n |   optD_median_ret |   optD_p10_ret |   optD_median_dd |   QQQ_median_ret |   QQQ_p10_ret |   QQQ_median_dd |
|:--------------|----:|------------------:|---------------:|-----------------:|-----------------:|--------------:|----------------:|
| QQQ vol > 35% |  68 |               1.6 |           -5   |             -4.7 |              6.8 |          -8.1 |           -11.2 |
| 25-35%        | 137 |               1.7 |           -5.4 |             -4.1 |              6.9 |         -12.1 |            -9.5 |
| < 25%         | 837 |               2.7 |           -2.8 |             -4.2 |              4.6 |          -6.9 |            -7.1 |
