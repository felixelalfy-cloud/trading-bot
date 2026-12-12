# MRD executed in a mega-cap STOCK basket (no ETF) (12 Dec 2026 pm, worker)

Signal days in market: 32%; round trips/yr ~50

| what       |   cost_side | period   |   cagr |   sharpe |   maxdd |     t |   beta |   alpha_yr |   alpha_t |
|:-----------|------------:|:---------|-------:|---------:|--------:|------:|-------:|-----------:|----------:|
| QQQ itself |      0.0003 | 2005-15  |    7.8 |     0.63 |   -17.3 |  2.1  |   0.4  |        3.5 |      1.12 |
| QQQ itself |      0.0003 | 2016-26  |   18.2 |     1.24 |   -15.9 |  4.11 |   0.4  |       10   |      3    |
| B4 basket  |      0.0005 | 2005-15  |    7.5 |     0.54 |   -17.1 |  1.81 |   0.42 |        3.3 |      0.85 |
| B4 basket  |      0.0005 | 2016-26  |   17.2 |     1.09 |   -16.2 |  3.6  |   0.4  |        9.3 |      2.41 |
| B4 basket  |      0.001  | 2005-15  |    2.4 |     0.23 |   -28.9 |  0.75 |   0.42 |       -1.6 |     -0.42 |
| B4 basket  |      0.001  | 2016-26  |   11.3 |     0.76 |   -19   |  2.52 |   0.4  |        4.2 |      1.1  |
| B4 basket  |      0.0025 | 2005-15  |  -11.7 |    -0.72 |   -75.1 | -2.4  |   0.41 |      -16.4 |     -4.2  |
| B4 basket  |      0.0025 | 2016-26  |   -4.4 |    -0.21 |   -52.8 | -0.69 |   0.4  |      -11   |     -2.83 |
| B7 basket  |      0.0005 | 2005-15  |   10.5 |     0.68 |   -16.5 |  2.25 |   0.46 |        5.7 |      1.37 |
| B7 basket  |      0.0005 | 2016-26  |   24   |     1.33 |   -19.6 |  4.41 |   0.46 |       14.1 |      3.39 |
| B7 basket  |      0.001  | 2005-15  |    5.2 |     0.38 |   -19.6 |  1.28 |   0.46 |        0.8 |      0.19 |
| B7 basket  |      0.001  | 2016-26  |   17.8 |     1.04 |   -21.4 |  3.43 |   0.46 |        9   |      2.16 |
| B7 basket  |      0.0025 | 2005-15  |   -9.2 |    -0.49 |   -67.5 | -1.63 |   0.46 |      -13.9 |     -3.32 |
| B7 basket  |      0.0025 | 2016-26  |    1.1 |     0.15 |   -30.1 |  0.5  |   0.46 |       -6.3 |     -1.5  |
| QQQ hold   |    nan      | 2005-15  |   10.7 |     0.59 |   -53.4 |  1.95 | nan    |      nan   |    nan    |
| QQQ hold   |    nan      | 2016-26  |   18.1 |     0.85 |   -35.1 |  2.82 | nan    |      nan   |    nan    |
## IBKR fee check (web, 12 Dec 2026): IBKR Ireland US stocks TIERED = USD 0.0035/share, min USD 0.35/order (fixed: 0.005, min 1.00); NSCC 0.0002/share; SEC 0.0000206 x sales.
Source: https://interactivebrokers.ie/en/pricing/commissions-stocks.php?region=americas

## Verdict: a REAL-MONEY ROUTE FOR MRD exists, but only from ~5k USD and with automation
- QQQ signal, executed as an equal-weight basket of big Nasdaq stocks (EU retail can buy US stocks; no KID problem):
  at 0.05%/side B4 (AAPL/MSFT/AMZN/GOOGL) Sharpe 0.54 / 1.09, B7 0.68 / 1.33 (2005-15 / 2016-26) vs QQQ-MRD 0.63 / 1.24. At 0.10%/side B7 0.38 / 1.04; at 0.25% it loses.
- Tiered cost per side = 0.35 USD / position size (+ ~0.01-0.02% spread): 1k EUR (7 x ~165 USD) ~0.23% -> NO; 3k ~0.08%; 5k+ (7 x ~800 USD) ~0.05% -> YES.
- Practical: ~50 round trips/yr x 7 orders, at 15:50 NY (21:50 Berlin); IBKR offers MOC orders (fill AT the close, unlike Alpaca). Needs an IBKR API script or daily manual entry. Survivorship: B7 = today's winners; trust B4 / QQQ-like numbers.
- Open path for when the account is >= ~5k USD and the paper test passes. Felix decides; nothing placed.
