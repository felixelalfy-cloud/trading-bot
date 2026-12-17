# MRD tilt by implied correlation / VVIX, controlled for VIX (17 Dec 2026, run H)

MRD book (QQQ/SMH/XLK live rule). hiX = feature above trailing 252d median. Regression on MRD-active days: next-day book return ~ hiVIX + hiX (HAC t).
Tilt: multiplier 1.5 if hiX else 0.5, rescaled to mean 1 on active days (same average exposure).

| feature | half | b(hiX) bp | t | b(hiVIX) bp | t | live Sharpe | tilt Sharpe | live CAGR | tilt CAGR | live DD | tilt DD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| COR1M | 2007-2016 | +16.1 | +2.43 | +4.1 | +0.60 | 0.75 | 0.84 | 9.2% | 13.9% | -16% | -21% |
| COR1M | 2017-2026 | +21.4 | +1.96 | +14.8 | +1.53 | 1.37 | 1.37 | 24.4% | 33.2% | -19% | -24% |
| COR3M | 2007-2016 | +11.8 | +1.59 | +6.5 | +0.89 | 0.75 | 0.79 | 9.2% | 13.1% | -16% | -21% |
| COR3M | 2017-2026 | +10.9 | +1.00 | +21.0 | +2.18 | 1.37 | 1.28 | 24.4% | 30.9% | -19% | -27% |
| VVIX | 2007-2016 | +7.4 | +1.18 | +10.8 | +1.65 | 0.75 | 0.78 | 9.2% | 11.9% | -16% | -20% |
| VVIX | 2017-2026 | +15.3 | +1.52 | +21.7 | +2.23 | 1.37 | 1.41 | 24.4% | 30.3% | -19% | -15% |
| VIX (control) | 2007-2016 | +nan | +nan | +13.9 | +2.20 | 0.75 | 0.77 | 9.2% | 12.5% | -16% | -21% |
| VIX (control) | 2017-2026 | +nan | +nan | +27.3 | +3.02 | 1.37 | 1.34 | 24.4% | 31.7% | -19% | -22% |

Verdict:
- COR1M: FAIL (t beyond VIX +2.43/+1.96, Sharpe change +0.10/+0.00)
- COR3M: FAIL (t beyond VIX +1.59/+1.00, Sharpe change +0.04/-0.09)
- VVIX: FAIL (t beyond VIX +1.18/+1.52, Sharpe change +0.03/+0.04)
