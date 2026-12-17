# MRD autocorr size rule (17 Dec 2026, run M)

0.5 if 0..+0.10, 0 if > +0.10 (known at the close, applied next day). Live MRD book QQQ/SMH/XLK (autocorr of QQQ for all legs),
0.03%/side. Pre-registered adoption: Sharpe loss <= 0.05 in 2016-26 AND 2008-15, plus the US 1927-98 RSI path check (m1_rsi2_1927.md)
loses at most half as much as unscaled.

| period | base Sharpe/CAGR/DD | scaled Sharpe/CAGR/DD | avg scale |
|---|---|---|---|
| 2001-07 | 0.42 / 6.2% / -33.7% | 0.42 / 5.7% / -21.2% | 0.82 |
| 2008-15 | 0.70 / 9.0% / -15.8% | 0.63 / 7.3% / -14.7% | 0.80 |
| 2016-26 | 1.37 / 23.5% / -19.3% | 1.30 / 19.7% / -19.3% | 0.89 |

US market RSI path 1927-62: unscaled sum -38.8%, scaled sum -20.5%

US market RSI path 1963-98: unscaled sum -153.1%, scaled sum -12.7%
