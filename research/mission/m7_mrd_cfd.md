# M7: MRD via IBKR US ETF CFDs (13 Dec 2026)

M7: MRD via IBKR US ETF CFDs (13 Dec 2026, worker). IBKR Ireland: EEA retail cannot buy US ETFs (no KID) 'but they can be
traded as CFDs'. US share CFD commission USD 0.005/share, min USD 1.00/order (interactivebrokers.ie commissions-cfd-share).
Long financing assumed benchmark (Fed funds, FRED DFF) + 1.5%/yr, per calendar night held. Half-spread 0.01%.
Same MRD signal as m7_cost_size.py (QQQ/SMH/XLK). Variants: account 1,150 / 3,000 / 5,750 USD; 'QQQ only' (100% slot) vs
'3 slots' (1/3 each); leverage 1x or 2x (ESMA retail share-CFD margin 20% -> max 5x). Unseen 2006-15 and fit 2016-26.
Whole shares ignored (price level differs historically); min-fee effect is modelled exactly.

|   acct_usd | variant   |   lev |   cost_side_pct |   sharpe 06-15 |   cagr 06-15 |   dd 06-15 |   sharpe 16-26 |   cagr 16-26 |   dd 16-26 |
|-----------:|:----------|------:|----------------:|---------------:|-------------:|-----------:|---------------:|-------------:|-----------:|
|       1150 | QQQ only  |     1 |           0.097 |           0.15 |          1.1 |      -20.5 |           0.68 |          9   |      -18.7 |
|       1150 | QQQ only  |     2 |           0.053 |           0.46 |          9.2 |      -32.8 |           0.99 |         27.3 |      -32.1 |
|       1150 | 3 slots   |     1 |           0.271 |          -1.25 |        -15.7 |      -82.3 |          -0.22 |         -4.8 |      -46.7 |
|       1150 | 3 slots   |     2 |           0.14  |          -0.24 |         -9   |      -65.5 |           0.59 |         15.2 |      -42.3 |
|       3000 | QQQ only  |     1 |           0.043 |           0.53 |          6.5 |      -17.4 |           1.06 |         15.1 |      -16.8 |
|       3000 | QQQ only  |     2 |           0.027 |           0.65 |         15.2 |      -32.5 |           1.18 |         34.4 |      -30.7 |
|       3000 | 3 slots   |     1 |           0.11  |           0    |         -0.8 |      -27   |           0.78 |         12.2 |      -22.3 |
|       3000 | 3 slots   |     2 |           0.06  |           0.39 |          7.1 |      -34.1 |           1.09 |         35.7 |      -38.7 |
|       5750 | QQQ only  |     1 |           0.027 |           0.65 |          8.2 |      -17.4 |           1.18 |         17   |      -16.3 |
|       5750 | QQQ only  |     2 |           0.019 |           0.71 |         17   |      -32.5 |           1.24 |         36.6 |      -30.3 |
|       5750 | 3 slots   |     1 |           0.062 |           0.38 |          4.1 |      -18.5 |           1.08 |         17.8 |      -20.9 |
|       5750 | 3 slots   |     2 |           0.036 |           0.58 |         12.4 |      -31.4 |           1.24 |         42.5 |      -37.6 |

QQQ buy & hold: Sharpe 0.62 / 0.85, CAGR 11.7 / 18.1, DD -53.4 / -35.1.