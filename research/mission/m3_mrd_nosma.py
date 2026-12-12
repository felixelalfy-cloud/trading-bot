"""MRD: drop the SMA200 condition on the RSI2 path? (12 Dec 2026, worker). Live: IBS<0.3 OR (RSI2<20 AND >SMA200).
Variant V1: IBS<0.3 OR RSI2<20. V2: IBS<0.3 OR (RSI2<20 AND <SMA200) (RSI path only in downtrends). V3: IBS<0.3 only.
Same exit as live (next close unless signal again). 1/3 per ETF, 0.03%/side. Switch only if +0.05 Sharpe in BOTH periods."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK'], start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; COST = 0.0003
def port(kind):
    legs = []
    for s in ['QQQ','SMH','XLK']:
        c = C[s].dropna(); h, l = H[s].reindex(c.index), L[s].reindex(c.index)
        ibs = (c - l) / (h - l).replace(0, np.nan); r = rsi2(c) < 20; up = c > c.rolling(200).mean()
        on = {'live': (ibs < .3) | (r & up), 'V1': (ibs < .3) | r, 'V2': (ibs < .3) | (r & ~up), 'V3': ibs < .3}[kind].astype(float)
        legs.append(on.shift(1) * c.pct_change() - on.diff().abs().shift(1).fillna(0) * COST)
    return pd.concat(legs, axis=1).mean(axis=1)
rows = []
for k in ['live','V1','V2','V3']:
    x = port(k)
    for per, a, b in [('2005-15','2005','2015'), ('2016-26','2016','2026')]:
        rows.append(dict(rule=k, period=per, **stats(x.loc[a:b])))
df = pd.DataFrame(rows); print(df.to_markdown(index=False))
p = df.pivot(index='rule', columns='period', values='sharpe'); print('\nSharpe minus live:'); print((p - p.loc['live']).round(2).to_markdown())
