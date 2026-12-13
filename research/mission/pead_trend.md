# PEAD x market trend (13 Dec 2026)

PEAD x market trend (13 Dec 2026, worker): events (live rule) split by SPY above / below its 200-day average on the
reaction day. Outcome x40. If drift is much weaker below the SMA200 in both halves and both sets (t >= 2) -> a gate.

| set     | period   |   n_up |   up_x40 |   n_down |   down_x40 |   t_up_minus_down |
|:--------|:---------|-------:|---------:|---------:|-----------:|------------------:|
| live107 | 2006-15  |    118 |     3.08 |       52 |       1.5  |              0.78 |
| live107 | 2016-26  |    180 |     3.66 |       37 |       0.89 |              1.64 |
| wide    | 2006-15  |    289 |     1.79 |      110 |       0.56 |              0.83 |
| wide    | 2016-26  |    427 |     0.35 |      106 |       2.13 |             -1.3  |
| mid     | 2006-15  |    378 |     0.75 |      143 |       3.11 |             -1.36 |
| mid     | 2016-26  |    817 |    -0.11 |      164 |       4.06 |             -2.73 |
