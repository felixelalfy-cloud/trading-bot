"""MRD leverage (config p.lev) next to 0.5 ROT: lev 1.0 / 1.5 / 2.0. Gross capped at 1.9 (engine fit_gross), borrowing cost 6%/yr
on gross above 1.0 (real-money view; Alpaca paper charges none). Does it beat QQQ on return with less drawdown?"""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK','TLT','IAU'], start='2003-01-01', auto_adjust=True, progress=False); C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); idx = C.index; COST = 0.0003
P = {}
for s in ['QQQ','SMH','XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    P[s] = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
last = pd.Series(idx, index=idx).groupby(idx.to_period('M')).transform('max') == idx
mom = C[['TLT','IAU']] / C[['TLT','IAU']].shift(126) - 1; tgt = pd.DataFrame(np.nan, index=idx, columns=['TLT','IAU'])
for d in idx[last]:
    m = mom.loc[d].dropna(); m = m[m > 0]; row = {'TLT': 0.0, 'IAU': 0.0}
    if len(m): row[m.idxmax()] = 1.0
    tgt.loc[d] = pd.Series(row)
W = tgt.ffill().fillna(0).shift(1).fillna(0) * 0.5
rows = []
for lev in (1.0, 1.5, 2.0):
    w = pd.DataFrame({s: P[s] * lev / 3 for s in P}).join(W)
    g = w.sum(axis=1); sc = (1.9 / g).clip(upper=1.0).fillna(1.0); w = w.mul(sc, axis=0)      # gross cap 1.9
    r = (w * R[w.columns]).sum(axis=1) - w.diff().abs().sum(axis=1).fillna(0) * COST
    fin = (w.sum(axis=1) - 1).clip(lower=0) * 0.06 / 252
    for nm, x in [(f'MRD lev {lev} + 0.5 ROT (paper, no interest)', r), (f'MRD lev {lev} + 0.5 ROT, 6% margin interest', r - fin)]:
        for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
            rows.append(dict(name=nm, period=per, **stats(x.loc[a:b]), avg_gross=round(w.sum(axis=1).loc[a:b].mean(), 2)))
for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
    rows.append(dict(name='QQQ', period=per, **stats(R['QQQ'].loc[a:b]), avg_gross=1.0))
md = ["# MRD leverage next to ROT (gross cap 1.9x)\n", pd.DataFrame(rows).to_markdown(index=False)]
open('m4_leverage.md', 'w').write("\n".join(md)); print("\n".join(md))
