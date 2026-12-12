"""Does ROT protect MRD in a 2000-style bear? (12 Dec 2026, worker). TLT/IAU did not exist in 2000 -> proxies:
VUSTX (Vanguard long-term Treasury fund, total return) for TLT and GC=F (gold futures) for IAU. Same live rules:
MRD 1/3 per ETF + 0.5 x ROT (month-end, better of the two by 126-day return if > 0). Cost 0.03%/side. 2000-04 and checks vs 2006-15."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK','VUSTX','GC=F'], start='1998-01-01', end='2015-12-31', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; idx = C['QQQ'].dropna().index
C = C.reindex(idx).ffill(); H = H.reindex(idx); L = L.reindex(idx); R = C.pct_change(); COST = 0.0003
legs = []
for s in ['QQQ','SMH','XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    on = ((ibs < .3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float)
    on[C[s].isna() | H[s].isna()] = np.nan
    legs.append((on.shift(1) * R[s] - on.diff().abs().shift(1).fillna(0) * COST))
mrd = pd.concat(legs, axis=1).mean(axis=1, skipna=True).fillna(0)
A = ['VUSTX','GC=F']; last = pd.Series(idx, index=idx).groupby(idx.to_period('M')).transform('max') == idx
mom = C[A] / C[A].shift(126) - 1; tgt = pd.DataFrame(np.nan, index=idx, columns=A)
for d in idx[last]:
    mm = mom.loc[d].dropna(); mm = mm[mm > 0]; row = {a: 0.0 for a in A}
    if len(mm): row[mm.idxmax()] = 1.0
    tgt.loc[d] = pd.Series(row)
W = tgt.ffill().fillna(0).shift(1).fillna(0) * 0.5
rot = (W * R[A].fillna(0)).sum(axis=1) - W.diff().abs().sum(axis=1).fillna(0) * COST
rows = []
for nm, x in [('MRD', mrd), ('ROT proxy (0.5)', rot), ('MRD + 0.5 ROT proxy', mrd + rot), ('QQQ', R['QQQ'])]:
    for per, a, b in [('2000-02','2000','2002'), ('2000-04','2000','2004'), ('2006-15 (check)','2006','2015')]:
        rows.append(dict(name=nm, period=per, **stats(x.loc[a:b])))
print(pd.DataFrame(rows).to_markdown(index=False))
y = (mrd + rot).loc['2000':'2004']; print('\nMRD+ROT proxy per year %:'); print((y.groupby(y.index.year).apply(lambda z: (1+z).prod()-1)*100).round(1).to_frame().T.to_markdown())
