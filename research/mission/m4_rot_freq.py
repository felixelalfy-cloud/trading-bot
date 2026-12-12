"""ROT sleeve weight next to MRD (12 Dec 2026, worker): 0.5 (live) vs 0.75 / 1.0. Gross cap 1.9. Change only if Sharpe +0.05 in BOTH
periods and DD not worse by > 3 pts. Also report CAGR (Felix wants return)."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK','TLT','IAU'], start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); idx = C.index; COST = 0.0003
P = {}
for s in ['QQQ','SMH','XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    P[s] = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
import sys
FREQ = sys.argv[1]
last = pd.Series(idx, index=idx).groupby(idx.to_period(FREQ)).transform('max') == idx
mom = C[['TLT','IAU']] / C[['TLT','IAU']].shift(126) - 1; tgt = pd.DataFrame(np.nan, index=idx, columns=['TLT','IAU'])
for d in idx[last]:
    mm = mom.loc[d].dropna(); mm = mm[mm > 0]; row = {'TLT': 0.0, 'IAU': 0.0}
    if len(mm): row[mm.idxmax()] = 1.0
    tgt.loc[d] = pd.Series(row)
T = tgt.ffill().fillna(0).shift(1).fillna(0)
rows = []
for wr in (0.5,):
    w = pd.DataFrame({s: P[s] / 3 for s in P}).join(T * wr)
    g = w.sum(axis=1); w = w.mul((1.9 / g).clip(upper=1.0).fillna(1.0), axis=0)
    x = (w * R[w.columns]).sum(axis=1) - w.diff().abs().sum(axis=1).fillna(0) * COST
    for per, a, b in [('2006-15','2006','2015'), ('2016-26','2016','2026')]:
        rows.append(dict(rot_w=wr, period=per, **stats(x.loc[a:b]), avg_gross=round(w.sum(axis=1).loc[a:b].mean(), 2)))
df = pd.DataFrame(rows); print(df.to_markdown(index=False))
