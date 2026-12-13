# Ex-dividend day in ETFs (13 Dec 2026)

Ex-dividend day in ETFs (13 Dec 2026, worker). Total return (adjusted close) on the ex-day vs other days.
If the price drops by less than the dividend (tax-driven), buying the cum-day close and selling the ex-day close earns it.
ETFs fixed in advance: SPY QQQ IWM XLU XLP VNQ (quarterly), TLT IEF LQD HYG PFF AGG (monthly). Halves 2005-15 / 2016-26.
Cost of the 1-day trade 0.06% round trip. Pass = same sign, |t| >= 2 both halves AND > cost.

| sym   | period   |   n_ex |   ex_bp |   other_bp |     t |
|:------|:---------|-------:|--------:|-----------:|------:|
| SPY   | 2005-15  |     44 |     7.5 |        3.4 |  0.27 |
| SPY   | 2016-26  |     43 |   -32.5 |        6.4 | -2.64 |
| QQQ   | 2005-15  |     45 |    12.8 |        4.8 |  0.5  |
| QQQ   | 2016-26  |     43 |    17.2 |        7.5 |  0.57 |
| IWM   | 2005-15  |     44 |   -19.4 |        4.2 | -1.13 |
| IWM   | 2016-26  |     43 |   -31.1 |        5.2 | -1.85 |
| XLU   | 2005-15  |     44 |    18   |        3.5 |  1.1  |
| XLU   | 2016-26  |     43 |    27.2 |        4   |  1.4  |
| XLP   | 2005-15  |     44 |    -0.8 |        4.3 | -0.44 |
| XLP   | 2016-26  |     43 |     8   |        3.5 |  0.31 |
| VNQ   | 2005-15  |     44 |    15.6 |        5.2 |  0.54 |
| VNQ   | 2016-26  |     43 |    23   |        2.7 |  1.04 |
| TLT   | 2005-15  |    131 |     3.6 |        3   |  0.07 |
| TLT   | 2016-26  |    131 |     1   |        0.1 |  0.09 |
| IEF   | 2005-15  |    132 |    -0   |        2.2 | -0.52 |
| IEF   | 2016-26  |    131 |    -0.3 |        0.5 | -0.19 |
| LQD   | 2005-15  |    131 |     0.4 |        2.1 | -0.45 |
| LQD   | 2016-26  |    131 |     3.1 |        1.1 |  0.4  |
| HYG   | 2005-15  |    104 |     5   |        1.9 |  0.37 |
| HYG   | 2016-26  |    131 |     5.1 |        1.9 |  0.74 |
| PFF   | 2005-15  |    104 |   -17.5 |        3.7 | -1.49 |
| PFF   | 2016-26  |    131 |     3.6 |        1.1 |  0.38 |
| AGG   | 2005-15  |    132 |    -2.2 |        1.9 | -1.33 |
| AGG   | 2016-26  |    131 |     2.1 |        0.7 |  0.42 |
