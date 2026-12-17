# Option D timing luck: decision day shifted by k trading days (17 Dec 2026, run K)

trading days earlier/later (k = -10..+10; 1,000 EUR, 1.40 EUR/order, 10-pt band, 0.05% spread, SHY as cash). If Sharpe swings a lot
with k, the backtest leans on lucky dates. Periods 2006-15 / 2016-26.

|   k |   ('sharpe', '2006-15') |   ('sharpe', '2016-26') |   ('cagr', '2006-15') |   ('cagr', '2016-26') |   ('maxdd', '2006-15') |   ('maxdd', '2016-26') |
|----:|------------------------:|------------------------:|----------------------:|----------------------:|-----------------------:|-----------------------:|
| -10 |                    0.77 |                    0.71 |                   8.1 |                   7.6 |                  -18.1 |                  -21.5 |
|  -8 |                    0.72 |                    0.77 |                   7.6 |                   8.3 |                  -17   |                  -21.6 |
|  -6 |                    0.78 |                    0.76 |                   8.2 |                   8.2 |                  -15.5 |                  -19.7 |
|  -4 |                    0.71 |                    0.74 |                   7.3 |                   8   |                  -18.4 |                  -19.3 |
|  -2 |                    1    |                    0.75 |                  10.6 |                   8.2 |                  -15.5 |                  -20.7 |
|   0 |                    0.97 |                    0.85 |                  10.1 |                   9.3 |                  -15.5 |                  -17.9 |
|   2 |                    0.9  |                    0.82 |                   9.3 |                   8.9 |                  -15.5 |                  -19.8 |
|   4 |                    0.91 |                    0.81 |                   9.4 |                   8.6 |                  -15.5 |                  -17.6 |
|   6 |                    0.91 |                    0.84 |                   9.3 |                   9   |                  -15.5 |                  -18   |
|   8 |                    0.99 |                    0.73 |                  10.3 |                   7.7 |                  -15.5 |                  -17.8 |
|  10 |                    0.84 |                    0.79 |                   9.1 |                   8.4 |                  -18.4 |                  -19.4 |

Verdict: k=0 reproduces the live yardstick (0.97 / 0.85, 10.1 / 9.3%). Across 11 decision days Sharpe 0.71-1.00 (2006-15) and
0.71-0.85 (2016-26); mean ~0.86 / ~0.78, CAGR ~9.0 / ~8.4%, worst DD up to -18 / -22%. The month-end date sits at the LUCKY end
in 2016-26 (best of 11). Rule unchanged (month-end is the natural, pre-registered date), but the honest expectation for option D is
Sharpe ~0.8, ~8-9%/yr, drawdowns to ~-20%, not 0.85 / 9.3 / -18.
