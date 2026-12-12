# M7: daily path risk per single leg, 1 contract, start 1,150 USD, 2006-26 (13 Dec 2026)

| leg   | contract   |   usd_yr |   usd_yr_2020_26 |   max_dd_usd | max_dd_pct   |   worst_12m |   worst_day |   sharpe | p_loss25   |   cap_for_dd25 |
|:------|:-----------|---------:|-----------------:|-------------:|:-------------|------------:|------------:|---------:|:-----------|---------------:|
| tme   | 2YY        |      253 |               59 |         -887 | -77%         |        -754 |        -300 |     0.87 | 1.6%       |           3500 |
| tme   | 5YY        |      330 |              244 |         -658 | -57%         |        -334 |        -280 |     0.98 | 2.1%       |           2600 |
| tme   | 10Y        |      250 |              184 |        -1029 | -89%         |        -648 |        -240 |     0.76 | 3.9%       |           4100 |
| auct  | 30Y        |      310 |              249 |         -721 | -63%         |        -582 |        -314 |     0.72 | 5.1%       |           2900 |
| auct  | 10Y        |      173 |              184 |         -960 | -83%         |        -792 |        -300 |     0.39 | 11.9%      |           3800 |

cap_for_dd25 = account size (USD) at which the 2006-26 max drawdown would have been 25%. p_loss25 = bootstrap chance of losing >25% of 1,150 in a year.
