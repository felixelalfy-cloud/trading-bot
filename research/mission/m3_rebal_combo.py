"""Combo test (12 Dec 2026, worker): live paper core (MRD lev 1 + 0.5 ROT TLT/IAU) plus the month-end rebalancing-flow sleeve
(long SPY the last 5 trading days of a month when SPY MTD < TLT MTD), weight 0.33 / 0.5 / 1.0 on top. Gross cap 1.9.
Rule fixed in advance: add on paper only if Sharpe rises by >= 0.05 in BOTH 2006-15 and 2016-26 AND max DD does not get worse by > 2 pts."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK','TLT','IAU','SPY'], start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); idx = C.index; COST = 0.0003
P = {}
for s in ['QQQ','SMH','XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    P[s] = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
m = idx.to_period('M'); last = pd.Series(idx, index=idx).groupby(m).transform('max') == idx
mom = C[['TLT','IAU']] / C[['TLT','IAU']].shift(126) - 1; tgt = pd.DataFrame(np.nan, index=idx, columns=['TLT','IAU'])
for d in idx[last]:
    mm = mom.loc[d].dropna(); mm = mm[mm > 0]; row = {'TLT': 0.0, 'IAU': 0.0}
    if len(mm): row[mm.idxmax()] = 1.0
    tgt.loc[d] = pd.Series(row)
W = tgt.ffill().fillna(0).shift(1).fillna(0) * 0.5
cs = C[['SPY','TLT']].dropna(); rs = cs.pct_change(); mm_ = cs.index.to_period('M')
pim = pd.Series(cs.groupby(mm_).cumcount(ascending=False).values, cs.index)
base = cs.groupby(mm_).transform('first') / (1 + rs.groupby(mm_).transform('first')); mtd = cs / base - 1; sp = mtd.SPY - mtd.TLT
f = pd.Series(np.nan, cs.index); sd = pim == 5; f[sd] = (sp[sd] < 0).astype(float); f[pim == 0] = 0; f = f.ffill().fillna(0)
F = f.reindex(idx).fillna(0).shift(1).fillna(0)
rows = []
for wf in (0.0, 0.33, 0.5, 1.0):
    w = pd.DataFrame({s: P[s] / 3 for s in P}).join(W); w['SPY'] = F * wf
    g = w.sum(axis=1); sc = (1.9 / g).clip(upper=1.0).fillna(1.0); w = w.mul(sc, axis=0)
    r = (w * R[w.columns]).sum(axis=1) - w.diff().abs().sum(axis=1).fillna(0) * COST
    for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
        rows.append(dict(flow_w=wf, period=per, **stats(r.loc[a:b]), avg_gross=round(w.sum(axis=1).loc[a:b].mean(), 2)))
df = pd.DataFrame(rows); print(df.to_markdown(index=False))
