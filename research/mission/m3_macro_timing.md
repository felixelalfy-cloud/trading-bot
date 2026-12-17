# Macro in/out timing: NFCI, jobless claims, yield curve (17 Dec 2026, run I)

Macro in/out timing for a low-turnover real-money account (17 Dec 2026, run I). NEW data (FRED): NFCI (Chicago Fed financial
conditions, weekly 1971+), ICSA (initial jobless claims, weekly 1967+), T10Y3M (yield curve, daily 1982+), DTB3 for cash.
Pre-registered rules, checked at each month-end with a 7-day publication lag, hold S&P 500 (^GSPC + 2%/yr dividend proxy before 1993,
SPY adj after) or 3m T-bills for the next month; cost 0.14%/switch (IBKR small account):
  A NFCI: out if NFCI > 0 (tighter than average)    B NFCI trend: out if NFCI 4w avg rose over 13 weeks
  C claims: out if ICSA 4w avg > 1.15 x its 52w low   D curve: out if T10Y3M < 0
Periods 1972-1999 / 2000-2026 (curve from 1983). Pass = Sharpe > buy & hold in BOTH periods and drawdown smaller.
Also QQQ 2000-26 as the asset (option D's core).

| asset   | period   | rule     |   time_in |   switches_yr |   n |   cagr |   sharpe |   maxdd |
|:--------|:---------|:---------|----------:|--------------:|----:|-------:|---------:|--------:|
| S&P     | 1972-99  | buy&hold |       100 |           0   | 336 |   12.2 |     0.39 |   -44.2 |
| S&P     | 1972-99  | A        |        54 |           0.6 | 336 |   11.9 |     0.51 |   -17.1 |
| S&P     | 1972-99  | B        |        52 |           2.5 | 336 |    7.9 |     0.14 |   -23.5 |
| S&P     | 1972-99  | C        |        76 |           1   | 336 |   11.3 |     0.38 |   -29.8 |
| S&P     | 1972-99  | D        |        98 |           0.2 | 215 |   16.5 |     0.7  |   -29.8 |
| S&P     | 2000-26  | buy&hold |       100 |           0   | 324 |    7.8 |     0.44 |   -50.8 |
| S&P     | 2000-26  | A        |        91 |           0.3 | 324 |    8   |     0.5  |   -44.7 |
| S&P     | 2000-26  | B        |        56 |           2.4 | 324 |    6.9 |     0.5  |   -44.7 |
| S&P     | 2000-26  | C        |        82 |           0.8 | 324 |    7.6 |     0.49 |   -28.7 |
| S&P     | 2000-26  | D        |        83 |           0.7 | 324 |    6   |     0.34 |   -50.8 |
| QQQ     | 2000-12  | buy&hold |       100 |           0   | 156 |   -2.1 |    -0.02 |   -81.1 |
| QQQ     | 2000-12  | A        |        82 |           0.5 | 156 |   -2.2 |    -0.05 |   -82.3 |
| QQQ     | 2000-12  | B        |        56 |           2.2 | 156 |   -1   |    -0.06 |   -79.1 |
| QQQ     | 2000-12  | C        |        75 |           0.8 | 156 |    4.2 |     0.2  |   -57.8 |
| QQQ     | 2000-12  | D        |        88 |           0.6 | 156 |   -1.4 |    -0.01 |   -73   |
| QQQ     | 2013-26  | buy&hold |       100 |           0   | 168 |   18.7 |     0.96 |   -32.6 |
| QQQ     | 2013-26  | A        |        99 |           0.1 | 168 |   16.9 |     0.89 |   -32.6 |
| QQQ     | 2013-26  | B        |        57 |           2.6 | 168 |   11.9 |     0.86 |   -13.7 |
| QQQ     | 2013-26  | C        |        88 |           0.9 | 168 |   13.7 |     0.76 |   -32.6 |
| QQQ     | 2013-26  | D        |        78 |           0.7 | 168 |   13.6 |     0.77 |   -32.5 |

Signals now (IN = hold stocks): {'A': True, 'B': False, 'C': True, 'D': True}
