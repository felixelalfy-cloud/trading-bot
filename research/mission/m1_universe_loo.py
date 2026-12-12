"""MRD universe robustness (12 Dec 2026, worker): leave-one-out and single ETFs, 2000-04 / 2005-15 / 2016-26, 0.03%/side.
Informs the later QQQ-only routes (MNQ / index CFD). No change to the paper universe planned."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK'], start='1998-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; COST = 0.0003
leg = {}
for s in ['QQQ','SMH','XLK']:
    c = C[s].dropna(); h, l = H[s].reindex(c.index), L[s].reindex(c.index)
    ibs = (c - l) / (h - l).replace(0, np.nan)
    on = ((ibs < .3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float)
    leg[s] = on.shift(1) * c.pct_change() - on.diff().abs().shift(1).fillna(0) * COST
rows = []
for combo in [['QQQ','SMH','XLK'], ['QQQ','SMH'], ['QQQ','XLK'], ['SMH','XLK'], ['QQQ'], ['SMH'], ['XLK']]:
    x = pd.concat([leg[s] for s in combo], axis=1, sort=True).mean(axis=1, skipna=True)
    for per, a, b in [('2000-04','2000','2004'), ('2005-15','2005','2015'), ('2016-26','2016','2026')]:
        rows.append(dict(etfs='+'.join(combo), period=per, **stats(x.loc[a:b])))
df = pd.DataFrame(rows); print(df.pivot(index='etfs', columns='period', values='sharpe').to_markdown())
print(); print(df.pivot(index='etfs', columns='period', values='maxdd').to_markdown())
