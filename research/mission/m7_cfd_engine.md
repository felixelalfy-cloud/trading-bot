# M7: CFD engine for a small IBKR account (13 Dec 2026)

M7: a 'CFD engine' for a ~3,000 USD IBKR account (13 Dec 2026, worker): MRD on QQQ (CFD, 1x when signal) + tme long and
auct short on TLT (CFD, 1x notional). Costs as m7_mrd_cfd.py / m7_bond_cfd.py (min fee USD 1; financing FF +/- 1.5%).
Also option D (UCITS, no CFDs) for comparison and 1,150 / 5,750 USD sizes. Gross exposure up to 2x on overlap days.

|   acct_usd | what                |   sharpe 06-15 |   cagr 06-15 |   dd 06-15 |   sharpe 16-26 |   cagr 16-26 |   dd 16-26 |
|-----------:|:--------------------|---------------:|-------------:|-----------:|---------------:|-------------:|-----------:|
|       1150 | MRD-QQQ CFD         |           0.15 |          1.1 |      -20.5 |           0.68 |          9   |      -18.7 |
|       1150 | bond CFD (tme+auct) |           0.42 |          3.4 |      -13.8 |           0.38 |          3.2 |      -14.7 |
|       1150 | CFD engine (both)   |           0.35 |          4.5 |      -17.8 |           0.77 |         12.4 |      -18.3 |
|       3000 | MRD-QQQ CFD         |           0.53 |          6.5 |      -17.4 |           1.06 |         15.1 |      -16.8 |
|       3000 | bond CFD (tme+auct) |           0.69 |          5.8 |      -12.2 |           0.67 |          6   |      -12.4 |
|       3000 | CFD engine (both)   |           0.81 |         12.7 |      -17.5 |           1.24 |         22   |      -16.2 |
|       5750 | MRD-QQQ CFD         |           0.65 |          8.2 |      -17.4 |           1.18 |         17   |      -16.3 |
|       5750 | bond CFD (tme+auct) |           0.77 |          6.6 |      -12.1 |           0.76 |          6.8 |      -11.7 |
|       5750 | CFD engine (both)   |           0.95 |         15.3 |      -17.4 |           1.38 |         24.9 |      -15.6 |

QQQ b&h Sharpe 0.62/0.85, CAGR 11.7/18.1, DD -53.4/-35.1.
3,000 USD CFD engine per year (%): {2006: -1.0, 2007: 10.7, 2008: 23.8, 2009: 33.0, 2010: 31.4, 2011: 5.7, 2012: 5.9, 2013: 16.8, 2014: 8.7, 2015: -1.8, 2016: 25.3, 2017: 18.4, 2018: 16.0, 2019: 23.1, 2020: 58.8, 2021: 17.0, 2022: 7.9, 2023: 11.5, 2024: 22.6, 2025: 33.6, 2026: 12.6}; years up 19 of 21
