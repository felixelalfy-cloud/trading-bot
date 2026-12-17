# MRD x equity put/call, controlled for VIX (17 Dec 2026, run H)

pc = equity P/C z (5d vs 252d) > 1. Regression on MRD-active days, HAC 5 lags. Tilt = MRD weights x1.5 on pc days, MRD gross capped at 1.0.

| period | n | b(pc) bp | t | b(hiVIX) bp | t | b(VIX z) bp | t | live Sharpe/CAGR/DD | tilt Sharpe/CAGR/DD |
|---|---|---|---|---|---|---|---|---|---|
| 2007-2012 | 602 | +20.2 | +0.93 | -6.8 | -0.32 | +12.0 | +1.11 | 0.76 / 10.7% / -15% | 0.77 / 11.0% / -16% |
| 2013-2019 | 754 | +12.3 | +0.88 | -6.0 | -0.64 | +6.2 | +1.27 | 0.98 / 10.2% / -16% | 1.03 / 10.9% / -15% |
| 2020-2026 | 743 | +46.6 | +1.62 | -28.3 | -1.23 | +30.1 | +2.47 | 1.44 / 28.9% / -19% | 1.45 / 29.6% / -19% |

Share of MRD-active days with pc z > 1: 11%. Note: MRD gross is often already 1.0 on panic days (all 3 ETFs on) -> the cap limits the tilt.
