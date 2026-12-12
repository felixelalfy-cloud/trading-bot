"""Idle-capital fill (12 Dec 2026, worker): the paper core (MRD + 0.5 ROT) leaves ~25-30% cash. Variants:
F1: fill idle cash (up to gross 1.0) with QQQ only while QQQ > SMA200. F2: fill with SPY while SPY > SMA200. F3: fill with QQQ always.
Rule: adopt only if Sharpe does not drop by > 0.05 in any period (2006-15 / 2016-26) AND max DD not worse by > 3 pts AND CAGR higher in both."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK','TLT','IAU','SPY'], start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); idx = C.index; COST = 0.0003
P = {}
for s in ['QQQ','SMH','XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    P[s] = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
last = pd.Series(idx, index=idx).groupby(idx.to_period('M')).transform('max') == idx
mom = C[['TLT','IAU']] / C[['TLT','IAU']].shift(126) - 1; tgt = pd.DataFrame(np.nan, index=idx, columns=['TLT','IAU'])
for d in idx[last]:
    mm = mom.loc[d].dropna(); mm = mm[mm > 0]; row = {'TLT': 0.0, 'IAU': 0.0}
    if len(mm): row[mm.idxmax()] = 1.0
    tgt.loc[d] = pd.Series(row)
base = pd.DataFrame({s: P[s] / 3 for s in P}).join(tgt.ffill().fillna(0).shift(1).fillna(0) * 0.5)
R['QQQF'] = R['QQQ']; R['SPYF'] = R['SPY']
def run(w): return (w * R[w.columns]).sum(axis=1) - w.diff().abs().sum(axis=1).fillna(0) * COST
idle = (1 - base.sum(axis=1)).clip(lower=0)
up_q = (C.QQQ > C.QQQ.rolling(200).mean()).astype(float).shift(1).fillna(0)
up_s = (C.SPY > C.SPY.rolling(200).mean()).astype(float).shift(1).fillna(0)
rows = []
for nm, w in [('core (live)', base), ('F1 idle->QQQ if >SMA200', base.assign(QQQF=idle * up_q)),
              ('F2 idle->SPY if >SMA200', base.assign(SPYF=idle * up_s)), ('F3 idle->QQQ always', base.assign(QQQF=idle))]:
    x = run(w)
    for per, a, b in [('2006-15','2006','2015'), ('2016-26','2016','2026')]:
        rows.append(dict(variant=nm, period=per, **stats(x.loc[a:b]), avg_gross=round(w.sum(axis=1).loc[a:b].mean(), 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
