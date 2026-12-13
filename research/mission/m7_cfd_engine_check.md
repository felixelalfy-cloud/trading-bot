# CFD engine: adversarial checks (13 Dec 2026)

Adversarial checks of the CFD engine (m7_cfd_engine.py), 3,000 USD (13 Dec 2026, worker):
(a) +5 bp slippage per MRD side (15:50 entry vs close) and +2 bp per bond side; (b) MRD-QQQ in 2000-05 (dot-com, before TLT);
(c) month-block bootstrap of 2006-15: P(Sharpe < 0.5); (d) 2006-15 t-stat; (e) how many orders per year (manual workload).

| case                         |   sharpe 06-15 |   cagr 06-15 |   t 06-15 |   sharpe 16-26 |   cagr 16-26 |   t 16-26 |
|:-----------------------------|---------------:|-------------:|----------:|---------------:|-------------:|----------:|
| base                         |           0.81 |         12.7 |      2.57 |           1.24 |         22   |      4.09 |
| +5bp MRD, +2bp bond slippage |           0.46 |          6.4 |      1.45 |           0.88 |         14.8 |      2.92 |
| +10bp MRD, +5bp bond         |           0.08 |         -0   |      0.25 |           0.5  |          7.4 |      1.66 |

(b) MRD-QQQ CFD with slippage 2003-05 only (yfinance download starts 2003, so NOT a dot-com test): Sharpe 0.45, CAGR 4.4%, max DD -17.3% (QQQ b&h Sharpe 0.94, DD -15.9%)
(c) bootstrap 2006-15 (with slippage), months resampled: median Sharpe 0.46, p5 0.08, P(Sharpe < 0.5) 56%, P(< 0) 2.4%
(e) orders per year 2016-26: ~150 (MRD round trips ~51/yr, each needs an order at ~15:50 NY = 21:50 Berlin)

## (f) alpha vs QQQ, 3,000 USD, MOC fills

| period   |   cagr |   sharpe |   maxdd |    t |   beta |   alpha_yr |   alpha_t |
|:---------|-------:|---------:|--------:|-----:|-------:|-----------:|----------:|
| 06-15    |   12.7 |     0.81 |   -17.5 | 2.57 |   0.42 |        7.7 |      1.79 |
| 16-26    |   22   |     1.24 |   -16.2 | 4.09 |   0.41 |       13.4 |      3.05 |
| 2020-26  |   22.7 |     1.17 |   -16.2 | 3.07 |   0.41 |       14.3 |      2.33 |


## (g) leave-one-leg-out, 3,000 USD, MOC

| combo        |   sharpe 06-15 |   cagr 06-15 |   dd 06-15 |   sharpe 16-26 |   cagr 16-26 |   dd 16-26 |
|:-------------|---------------:|-------------:|-----------:|---------------:|-------------:|-----------:|
| MRD+tme+auct |           0.81 |         12.7 |      -17.5 |           1.24 |         22   |      -16.2 |
| MRD+tme      |           0.78 |         10.6 |      -17.5 |           1.15 |         17.5 |      -18.1 |
| MRD+auct     |           0.6  |          8.6 |      -17.4 |           1.16 |         19.5 |      -16   |
| tme+auct     |           0.69 |          5.8 |      -12.2 |           0.67 |          6   |      -12.4 |


## (h) retail financing: IBKR share CFDs BM +/- 1.5% plus 1% for MiFID retail -> +/- 2.5% (interactivebrokers.co.uk ibkr-share-cfds, 13 Dec 2026)

|   fin_spread |   acct |   sharpe 06-15 |   cagr 06-15 |   sharpe 16-26 |   cagr 16-26 |
|-------------:|-------:|---------------:|-------------:|---------------:|-------------:|
|        0.015 |   2000 |           0.67 |         10.1 |           1.09 |         18.9 |
|        0.015 |   3000 |           0.81 |         12.7 |           1.24 |         22   |
|        0.015 |   6000 |           0.96 |         15.4 |           1.39 |         25.1 |
|        0.025 |   2000 |           0.63 |          9.4 |           1.05 |         18   |
|        0.025 |   3000 |           0.77 |         12   |           1.2  |         21.1 |
|        0.025 |   6000 |           0.92 |         14.7 |           1.34 |         24.2 |


## (i) MRD-QQQ CFD leg in the dot-com crash (3,000 USD, retail financing, MOC)

| period        |   mrd_cfd_sharpe |   mrd_cfd_cagr |   mrd_cfd_dd |   qqq_cagr |   qqq_dd |
|:--------------|-----------------:|---------------:|-------------:|-----------:|---------:|
| 2000-02 crash |             0.47 |           10.7 |        -30.5 |      -35.8 |    -83   |
| 2003-05       |             1.09 |           12.3 |         -9.9 |       18.9 |    -15.9 |

Per year %: {1999: 10.7, 2000: 36.9, 2001: 18.1, 2002: -16.3, 2003: 49.9, 2004: 0.8, 2005: -6.3} (bond legs need TLT, which starts 2002)
