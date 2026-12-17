"""Nasdaq-specific fear: VXN/VIX ratio -> QQQ minus SPY next 21 days (17 Dec 2026, run I). Idea: when Nasdaq implied vol is high
relative to S&P implied vol (tech-specific fear), tech is priced cheap and should beat the S&P (risk premium) -> could tilt option D /
MRD toward QQQ. Ratio z-score vs 252d, regression of non-overlapping 21d QQQ-SPY on z; also top/bottom quintile spread.
Periods 2002-13 / 2014-26. Pass = same sign, t >= 2 both."""
import os, numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__))
px = yf.download(['^VXN', '^VIX', 'QQQ', 'SPY'], start='2001-01-01', end='2026-12-17', auto_adjust=True, progress=False)['Close'].dropna()
ratio = px['^VXN'] / px['^VIX']; z = (ratio - ratio.rolling(252).mean()) / ratio.rolling(252).std()
rel = np.log(px['QQQ']).diff() - np.log(px['SPY']).diff()
f21 = rel[::-1].rolling(21).sum()[::-1].shift(-1)   # next 21 days, starting tomorrow
D = pd.DataFrame({'z': z, 'f': f21}).dropna()
rows = []
for per, a, b in [('2002-13', '2002', '2013'), ('2014-26', '2014', '2026')]:
    x = D.loc[a:b].iloc[::21]  # non-overlapping
    bt = np.polyfit(x.z, x.f, 1); res = x.f - np.polyval(bt, x.z); se = res.std() / (x.z.std() * np.sqrt(len(x)))
    y = D.loc[a:b]; q = pd.qcut(y.z, 5, labels=False)
    hi, lo = y.f[q == 4].iloc[::21], y.f[q == 0].iloc[::21]
    rows.append(dict(period=per, n=len(x), beta_bp_per_z=round(bt[0] * 1e4, 1), t=round(bt[0] / se, 2),
                     top_q_bp=round(hi.mean() * 1e4, 1), bottom_q_bp=round(lo.mean() * 1e4, 1),
                     diff_t=round((hi.mean() - lo.mean()) / np.sqrt(hi.var() / len(hi) + lo.var() / len(lo)), 2)))
T = pd.DataFrame(rows); o = T.to_markdown(index=False); print(o); print('now z', round(z.iloc[-1], 2), 'ratio', round(ratio.iloc[-1], 2))
open(os.path.join(H, 'm3_vxn_spread.md'), 'w').write('# VXN/VIX ratio -> QQQ vs SPY (17 Dec 2026, run I)\n\n' + __doc__ + '\n\n' + o + f'\n\nnow: ratio {ratio.iloc[-1]:.2f}, z {z.iloc[-1]:.2f}\n')
