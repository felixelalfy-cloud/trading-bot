"""MRD parameter map over 3 periods incl. 2000-04 (12 Dec 2026, worker): IBS threshold x RSI2 threshold, 3 ETFs, 0.03%/side.
Robustness only: is the live point (0.3, 20) in a broad plateau or on a peak? No change planned."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK'], start='1998-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; COST = 0.0003
pre = {}
for s in ['QQQ','SMH','XLK']:
    c = C[s].dropna(); h, l = H[s].reindex(c.index), L[s].reindex(c.index)
    pre[s] = (c, (c - l) / (h - l).replace(0, np.nan), rsi2(c), c > c.rolling(200).mean())
rows = []
for it in (0.2, 0.25, 0.3, 0.35, 0.4):
    for rt in (10, 15, 20, 25, 30):
        legs = []
        for s, (c, ibs, r, up) in pre.items():
            on = ((ibs < it) | ((r < rt) & up)).astype(float)
            legs.append(on.shift(1) * c.pct_change() - on.diff().abs().shift(1).fillna(0) * COST)
        x = pd.concat(legs, axis=1, sort=True).mean(axis=1, skipna=True)
        for per, a, b in [('2000-04','2000','2004'), ('2005-15','2005','2015'), ('2016-26','2016','2026')]:
            rows.append(dict(ibs=it, rsi=rt, period=per, sharpe=stats(x.loc[a:b])['sharpe']))
df = pd.DataFrame(rows)
for per in ['2000-04', '2005-15', '2016-26']:
    print(f'\nSharpe {per} (rows IBS threshold, cols RSI2 threshold):')
    print(df[df.period == per].pivot(index='ibs', columns='rsi', values='sharpe').to_markdown())
