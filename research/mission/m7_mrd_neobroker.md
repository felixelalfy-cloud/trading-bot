# MRD via a zero-commission neo-broker (Scalable PRIME+) vs Trade Republic

Route: Scalable PRIME+ (4.99 EUR/month; ETF orders >= 250 EUR on EIX cost 0; EIX/gettex quote until 22:00 Berlin = after the
US 15:50 decision at 21:50 Berlin). Cost model per side = half spread only (unknown at 21:50: grid 0.02/0.04/0.06/0.08%), plus
60 EUR/yr subscription. Trade Republic (1 EUR/order, LS Exchange to 23:00) for comparison. Signal = live MRD rule on QQQ/SMH/XLK
(UCITS twins assumed to track; EUR/USD ignored). Each round trip = 2 sides; held days use the engine's exit (1 day in practice).
Pass rule: unseen 2006-15 Sharpe >= 0.8 and beats QQQ b&h (0.62).

| broker          |   acct_eur | syms        |   half_spread_pct |   sharpe_06_15 |   cagr_06_15 |   sharpe_16_26 |   cagr_16_26 |
|:----------------|-----------:|:------------|------------------:|---------------:|-------------:|---------------:|-------------:|
| Scalable PRIME+ |       1000 | QQQ         |              0.02 |           0.3  |          3.2 |           0.91 |         12.8 |
| Scalable PRIME+ |       1000 | QQQ         |              0.04 |           0.15 |          1.2 |           0.77 |         10.5 |
| Scalable PRIME+ |       1000 | QQQ         |              0.06 |           0.01 |         -0.8 |           0.63 |          8.2 |
| Scalable PRIME+ |       1000 | QQQ         |              0.08 |          -0.13 |         -2.7 |           0.48 |          6.1 |
| Trade Republic  |       1000 | QQQ         |              0.04 |          -0.13 |         -2.6 |           0.47 |          5.9 |
| Scalable PRIME+ |       1000 | QQQ+SMH+XLK |              0.02 |           0.29 |          2.9 |           1.07 |         17.7 |
| Scalable PRIME+ |       1000 | QQQ+SMH+XLK |              0.04 |           0.13 |          0.9 |           0.95 |         15.3 |
| Scalable PRIME+ |       1000 | QQQ+SMH+XLK |              0.06 |          -0.03 |         -1.2 |           0.83 |         13   |
| Scalable PRIME+ |       1000 | QQQ+SMH+XLK |              0.08 |          -0.18 |         -3.1 |           0.7  |         10.7 |
| Trade Republic  |       1000 | QQQ+SMH+XLK |              0.04 |          -1.74 |        -21   |          -0.55 |         -9.9 |
| Scalable PRIME+ |       3000 | QQQ         |              0.02 |           0.59 |          7.4 |           1.19 |         17.3 |
| Scalable PRIME+ |       3000 | QQQ         |              0.04 |           0.45 |          5.3 |           1.05 |         15   |
| Scalable PRIME+ |       3000 | QQQ         |              0.06 |           0.3  |          3.3 |           0.91 |         12.7 |
| Scalable PRIME+ |       3000 | QQQ         |              0.08 |           0.16 |          1.2 |           0.76 |         10.4 |
| Trade Republic  |       3000 | QQQ         |              0.04 |           0.35 |          4   |           0.95 |         13.4 |
| Scalable PRIME+ |       3000 | QQQ+SMH+XLK |              0.02 |           0.6  |          7.1 |           1.32 |         22.5 |
| Scalable PRIME+ |       3000 | QQQ+SMH+XLK |              0.04 |           0.44 |          5   |           1.19 |         20   |
| Scalable PRIME+ |       3000 | QQQ+SMH+XLK |              0.06 |           0.28 |          2.9 |           1.07 |         17.6 |
| Scalable PRIME+ |       3000 | QQQ+SMH+XLK |              0.08 |           0.13 |          0.8 |           0.94 |         15.2 |
| Trade Republic  |       3000 | QQQ+SMH+XLK |              0.04 |          -0.19 |         -3.2 |           0.69 |         10.6 |
| Scalable PRIME+ |       5000 | QQQ         |              0.02 |           0.65 |          8.3 |           1.25 |         18.3 |
| Scalable PRIME+ |       5000 | QQQ         |              0.04 |           0.51 |          6.2 |           1.11 |         15.9 |
| Scalable PRIME+ |       5000 | QQQ         |              0.06 |           0.36 |          4.1 |           0.96 |         13.6 |
| Scalable PRIME+ |       5000 | QQQ         |              0.08 |           0.22 |          2.1 |           0.82 |         11.3 |
| Trade Republic  |       5000 | QQQ         |              0.04 |           0.45 |          5.3 |           1.05 |         14.9 |
| Scalable PRIME+ |       5000 | QQQ+SMH+XLK |              0.02 |           0.66 |          8   |           1.37 |         23.5 |
| Scalable PRIME+ |       5000 | QQQ+SMH+XLK |              0.04 |           0.5  |          5.8 |           1.24 |         21   |
| Scalable PRIME+ |       5000 | QQQ+SMH+XLK |              0.06 |           0.35 |          3.7 |           1.12 |         18.6 |
| Scalable PRIME+ |       5000 | QQQ+SMH+XLK |              0.08 |           0.19 |          1.6 |           0.99 |         16.2 |
| Trade Republic  |       5000 | QQQ+SMH+XLK |              0.04 |           0.12 |          0.8 |           0.94 |         15.2 |
| Scalable PRIME+ |      10000 | QQQ         |              0.02 |           0.69 |          8.9 |           1.29 |         19   |
| Scalable PRIME+ |      10000 | QQQ         |              0.04 |           0.55 |          6.8 |           1.15 |         16.6 |
| Scalable PRIME+ |      10000 | QQQ         |              0.06 |           0.41 |          4.7 |           1.01 |         14.2 |
| Scalable PRIME+ |      10000 | QQQ         |              0.08 |           0.26 |          2.7 |           0.86 |         11.9 |
| Trade Republic  |      10000 | QQQ         |              0.04 |           0.52 |          6.4 |           1.12 |         16.1 |
| Scalable PRIME+ |      10000 | QQQ+SMH+XLK |              0.02 |           0.71 |          8.6 |           1.4  |         24.2 |
| Scalable PRIME+ |      10000 | QQQ+SMH+XLK |              0.04 |           0.55 |          6.5 |           1.28 |         21.7 |
| Scalable PRIME+ |      10000 | QQQ+SMH+XLK |              0.06 |           0.39 |          4.3 |           1.15 |         19.3 |
| Scalable PRIME+ |      10000 | QQQ+SMH+XLK |              0.08 |           0.23 |          2.2 |           1.03 |         16.9 |
| Trade Republic  |      10000 | QQQ+SMH+XLK |              0.04 |           0.36 |          3.9 |           1.13 |         18.8 |

QQQ buy & hold Sharpe 0.62 / 0.85, CAGR 11.7 / 18.1% (06-15 / 16-26). Round trips per year: QQQ 50, SMH 53, XLK 49

