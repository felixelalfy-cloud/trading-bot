"""M4 yardsticks conditional on today's regime (12 Dec 2026, worker). Paper core = MRD (lev 1) + 0.5 ROT.
Forward 1-week / 1-month / 3-month returns of the core, split by whether QQQ was below its SMA200 at the start
(as now, Dec 2026). Both periods. Tells Felix what range to expect from the forward test that starts Mon 14 Dec."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2
px = yf.download(['QQQ','SMH','XLK','TLT','IAU'], start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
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
w = pd.DataFrame({s: P[s] / 3 for s in P}).join(tgt.ffill().fillna(0).shift(1).fillna(0) * 0.5)
core = (w * R[w.columns]).sum(axis=1) - w.diff().abs().sum(axis=1).fillna(0) * COST
eq = (1 + core).cumprod(); q = C['QQQ']; below = q < q.rolling(200).mean()
rows = []
for per, a, b in [('2006-15','2006','2015'), ('2016-26','2016','2026')]:
    for reg, m in [('QQQ below SMA200 (now)', below), ('QQQ above SMA200', ~below)]:
        for h, nm in [(5,'1 week'), (21,'1 month'), (63,'3 months')]:
            f = (eq.shift(-h) / eq - 1)[m].loc[a:b].dropna()
            fq = (q.shift(-h) / q - 1)[m].loc[a:b].dropna()
            rows.append(dict(period=per, regime=reg, horizon=nm, days=len(f), p10=round(f.quantile(.1)*100,1), median=round(f.median()*100,1),
                             p90=round(f.quantile(.9)*100,1), qqq_median=round(fq.median()*100,1), core_beats_qqq=f"{(f.values > fq.reindex(f.index).values).mean()*100:.0f}%"))
print(pd.DataFrame(rows).to_markdown(index=False))
