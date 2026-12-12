"""MRD held-day returns by weekday of the holding day (return earned that day), both periods. Change rule only if a weekday is
negative with t < -2 in BOTH periods (fixed in advance)."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2
px = yf.download(['QQQ','SMH','XLK'], start='2003-01-01', auto_adjust=True, progress=False); C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change()
rows = []
for s in ['QQQ','SMH','XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    pos = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
    x = R[s][pos > 0]; rows.append(pd.DataFrame({'r': x * 1e4, 'wd': x.index.dayofweek, 'y': x.index.year, 'sym': s}))
D = pd.concat(rows); D['per'] = np.where(D.y <= 2015, '2005-15', '2016-26'); D = D[D.y >= 2005]
g = D.groupby(['per', 'wd']).r.agg(['size', 'mean', 'std']); g['t'] = g['mean'] / (g['std'] / g['size'] ** .5)
g = g.round(2).reset_index(); g['wd'] = g.wd.map(dict(enumerate(['Mon', 'Tue', 'Wed', 'Thu', 'Fri'])))
md = ["# MRD: return on held days by weekday (bp/day, QQQ/SMH/XLK pooled)\n", g.to_markdown(index=False)]
open('m3_mrd_weekday.md', 'w').write("\n".join(md)); print("\n".join(md))
