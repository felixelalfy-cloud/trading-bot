# Month-end window in equity bond proxies (12 Dec 2026, worker) - FAIL (weak, not added)

| sym   | per     |   win_bp |   other_bp |   diff_t | years_pos   |
|:------|:--------|---------:|-----------:|---------:|:------------|
| XLU   | 2005-15 |      7.9 |        3   |     0.84 | 7/11        |
| XLU   | 2016-26 |      6.4 |        4.2 |     0.36 | 7/11        |
| VNQ   | 2005-15 |     17.3 |        3.4 |     1.36 | 7/11        |
| VNQ   | 2016-26 |     11.5 |        1.6 |     1.55 | 7/11        |
| IYR   | 2005-15 |     14.3 |        3   |     1.17 | 7/11        |
| IYR   | 2016-26 |     11.8 |        1.6 |     1.63 | 8/11        |
| XLP   | 2005-15 |     -0.2 |        4.9 |    -1.09 | 7/11        |
| XLP   | 2016-26 |      1.7 |        4   |    -0.45 | 6/11        |
| PFF   | 2005-15 |     15.4 |        0.6 |     1.68 | 9/9         |
| PFF   | 2016-26 |      6.1 |        0.5 |     1.84 | 9/11        |
| TLT   | 2005-15 |     14.6 |        1.1 |     2.86 | 11/11       |
| TLT   | 2016-26 |      9.9 |       -1.5 |     2.55 | 10/11       |

Correlation of monthly window returns with TLT window: {'IYR': -0.07, 'PFF': -0.02, 'TLT': 1.0, 'VNQ': -0.06, 'XLP': -0.08, 'XLU': 0.03}

VNQ+PFF basket:
2008-15 window 12.0 bp vs 3.6, t 0.87, sleeve (100% in window) Sharpe 0.41, %/yr 3.61
2016-26 window 8.8 bp vs 1.1, t 1.84, sleeve (100% in window) Sharpe 0.55, %/yr 2.46

Verdict: REITs (VNQ/IYR) and preferreds (PFF) rise in the last 3 days in both periods (t 1.2-1.8) and are UNcorrelated with the TLT window (corr ~0) - so it is not the Treasury index-extension effect, more like equity turn-of-month in high-yield stocks. Below t 2 alone; VNQ+PFF basket t 0.87/1.84, sleeve Sharpe 0.41/0.55 < 0.8. Not added. Utilities/staples nothing.
