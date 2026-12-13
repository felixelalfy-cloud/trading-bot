# ROT on unseen history 1975-2004 (synthetic 10y bond + gold monthly averages)

| variant | period | ROT CAGR | ROT Sharpe | t | maxDD | corr w/ market | market Sharpe | 50/50 mkt+ROT Sharpe | gain |
|---|---|---|---|---|---|---|---|---|---|
| skip0 | 1975-1989 | 16.8 | 0.49 | 1.88 | -27 | 0.10 | 0.58 | 0.71 | +0.13 |
| skip0 | 1990-2004 | 5.7 | 0.21 | 0.82 | -14 | -0.05 | 0.50 | 0.55 | +0.05 |
| skip0 | 1975-2004 | 11.1 | 0.37 | 2.05 | -27 | 0.06 | 0.54 | 0.63 | +0.09 |
| skip0 | 2005-2026 | 8.5 | 0.62 | 2.92 | -19 | -0.12 | 0.64 | 0.95 | +0.30 |
| skip1 | 1975-1989 | 15.8 | 0.44 | 1.70 | -27 | 0.09 | 0.58 | 0.68 | +0.10 |
| skip1 | 1990-2004 | 4.4 | 0.07 | 0.27 | -17 | -0.00 | 0.50 | 0.47 | -0.03 |
| skip1 | 1975-2004 | 10.0 | 0.31 | 1.67 | -27 | 0.07 | 0.54 | 0.58 | +0.04 |
| skip1 | 2005-2026 | 7.4 | 0.52 | 2.44 | -24 | -0.08 | 0.64 | 0.87 | +0.22 |
| REAL IEF/GLD ETFs | 2005-2026 | 8.1 | 0.51 | 2.38 | -33 | -0.00 | 0.66 | 0.84 | +0.18 |

Calibration: the averaged-gold method with skip-1 gives 2005-26 Sharpe 0.52 vs 0.51 with the real IEF/GLD ETFs -> skip1 rows are the fair ones.
VERDICT (deeper check of a live sleeve): ROT is much weaker on unseen 1975-2004: Sharpe 0.31 (t 1.67), 1990-2004 only 0.07;
50/50 with the market adds +0.04 Sharpe (vs +0.22 in 2005-26). Corr with stocks ~0 in all periods (diversifier holds), but the return
came mostly from the 2005-26 gold bull + falling yields. Keep on paper (not harmful, weight 0.5, crash role), but expect little;
do NOT raise its weight and do not count it as proven alpha for real money.

## TLT-like 30y bond leg (DGS30, 1978-2001), skip1
ROT with 30y bond (TLT-like), skip1, 1978-1989: CAGR 18.8%, Sharpe 0.49, t 1.69
ROT with 30y bond (TLT-like), skip1, 1990-2001: CAGR 3.8%, Sharpe -0.06, t -0.21
Same picture with long duration: 1978-89 Sharpe 0.49, 1990-2001 -0.06 -> confirms F4 (ROT weak before 2005).
