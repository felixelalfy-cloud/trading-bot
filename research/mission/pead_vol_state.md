# PEAD by market volatility state (13 Dec 2026)

PEAD by market volatility state at the reaction day (13 Dec 2026, worker; expectation for the high-vol start, not a filter).
Events = live rule, x40 excess vs SPY. QQQ 21-day vol (previous close) > 35% / 25-35% / < 25%.

| set     | qqq_vol   |   n |   mean_x40 |    t |   hit |
|:--------|:----------|----:|-----------:|-----:|------:|
| live107 | > 35%     |  28 |       4.08 | 1.67 |  0.61 |
| live107 | 25-35%    |  62 |       1.68 | 1.24 |  0.6  |
| live107 | < 25%     | 327 |       3.03 | 4.72 |  0.58 |
| wide    | > 35%     |  73 |       3.45 | 1.87 |  0.6  |
| wide    | 25-35%    | 161 |       0.95 | 0.96 |  0.52 |
| wide    | < 25%     | 768 |       1.16 | 2.89 |  0.54 |
