"""MRD sizing by dip depth (12 Dec 2026, worker). Live: 1/3 capital per ETF whenever on.
S1: 1/3 x (0.5 + 2.5*(0.3-IBS)) clipped 0.5..1.25 (deeper IBS = bigger). S2: 1/3 x 1.25 below SMA200, x 0.75 above (regime finding).
S3: 1/3 x (1.5 if RSI2<10 else 1.0). Same exits. 0.03%/side, resize cost counted. Switch only if +0.05 Sharpe in BOTH periods."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK'], start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; COST = 0.0003
def port(kind):
    legs = []; ex = []
    for s in ['QQQ','SMH','XLK']:
        c = C[s].dropna(); h, l = H[s].reindex(c.index), L[s].reindex(c.index)
        ibs = (c - l) / (h - l).replace(0, np.nan); r2 = rsi2(c); up = c > c.rolling(200).mean()
        on = ((ibs < .3) | ((r2 < 20) & up))
        if kind == 'live': m = pd.Series(1.0, c.index)
        elif kind == 'S1': m = (0.5 + 2.5 * (0.3 - ibs)).clip(0.5, 1.25)
        elif kind == 'S2': m = pd.Series(np.where(up, 0.75, 1.25), c.index)
        elif kind == 'S3': m = pd.Series(np.where(r2 < 10, 1.5, 1.0), c.index)
        w = (on.astype(float) * m.fillna(1.0)) / 3
        legs.append(w.shift(1) * c.pct_change() - w.diff().abs().shift(1).fillna(0) * COST); ex.append(w)
    return pd.concat(legs, axis=1).sum(axis=1), pd.concat(ex, axis=1).sum(axis=1)
rows = []
for k in ['live','S1','S2','S3']:
    x, g = port(k)
    for per, a, b in [('2005-15','2005','2015'), ('2016-26','2016','2026')]:
        rows.append(dict(sizing=k, period=per, **stats(x.loc[a:b]), avg_gross=round(g.loc[a:b].mean(), 2), max_gross=round(g.loc[a:b].max(), 2)))
df = pd.DataFrame(rows); print(df.to_markdown(index=False))
p = df.pivot(index='sizing', columns='period', values='sharpe'); print('\nSharpe minus live:'); print((p - p.loc['live']).round(2).to_markdown())
