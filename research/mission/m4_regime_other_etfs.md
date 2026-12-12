# Pre-registered: MRD-style dip buying on 12 other ETFs in the 'CPI > 3% + flat Fed balance sheet' regime (12 Dec 2026, worker)

| etf   |   sharpe_in |   sharpe_out | in_lower   |
|:------|------------:|-------------:|:-----------|
| SPY   |        0.17 |         0.7  | True       |
| DIA   |       -0.91 |         0.48 | True       |
| IWM   |        0.09 |         0.7  | True       |
| MDY   |       -0.28 |         0.62 | True       |
| EFA   |        0.14 |         0.64 | True       |
| EWJ   |        1.26 |         0.8  | False      |
| EWG   |       -0.27 |         0.39 | True       |
| EWU   |       -0.29 |         0.42 | True       |
| EEM   |        0.69 |         0.74 | True       |
| XLF   |        0.31 |         0.74 | True       |
| XLI   |       -0.46 |         0.62 | True       |
| XLV   |        0.09 |         0.7  | True       |

ETFs with lower in-regime Sharpe: 11 of 12; median Sharpe in 0.09 vs out 0.67

Read: the weakness is broad - 11 of 12 ETFs never used for MRD have a lower dip-buy Sharpe inside the regime (median 0.09 vs 0.67). So it is not a quirk of QQQ/SMH/XLK. Caveat: all ETFs share the same ~514 regime days (9 episodes), so this is cross-asset, not new time evidence. Decision: no gate on the live paper engine now (not proven out of time); the nightly regime line + forward test collect the time evidence. If Felix ever puts MRD on real money, do it outside this regime.
