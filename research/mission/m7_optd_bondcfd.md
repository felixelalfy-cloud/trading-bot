# Option D + bond-calendar CFD overlay (13 Dec 2026)

M7: option D (1,000 EUR, UCITS, frozen rule tools/optd_shadow.py) + overlay of the bond-calendar trades via TLT CFDs
(m7_bond_cfd.py legs, notional 1x / 2x of the account, fees at 1,150 USD). Overlay needs a margin account (CFD margin
~20% of notional, paid from the money-market part). 13 Dec 2026, worker. Periods 2006-15 / 2016-26.

| what                           |   sharpe 06-15 |   cagr 06-15 |   dd 06-15 |   sharpe 16-26 |   cagr 16-26 |   dd 16-26 |
|:-------------------------------|---------------:|-------------:|-----------:|---------------:|-------------:|-----------:|
| option D alone                 |           0.97 |         10.1 |      -15.4 |           0.85 |          9.3 |      -17.9 |
| option D + bond CFD overlay 1x |           1    |         13.8 |      -22.8 |           0.94 |         12.9 |      -22.8 |
| option D + bond CFD overlay 2x |           1.04 |         21.3 |      -32.3 |           1    |         20.7 |      -25.2 |
| QQQ buy & hold                 |           0.62 |         11.7 |      -53.4 |           0.85 |         18.1 |      -35.1 |
