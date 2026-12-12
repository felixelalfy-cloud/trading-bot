"""MRD entry by simple daily drop (12 Dec 2026, worker). Live entry: IBS<0.3 OR (RSI2<20 & >SMA200). Variants (same next-close exit,
hold while signal on): D1 day return <= -1%; D15 <= -1.5%; OR1 live OR day return <= -1.5%. 1/3 per ETF, 0.03%/side.
Switch/add only if +0.05 Sharpe in BOTH periods."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK'], start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; COST = 0.0003
def port(kind):
    legs = []
    for s in ['QQQ','SMH','XLK']:
        c = C[s].dropna(); h, l = H[s].reindex(c.index), L[s].reindex(c.index)
        ibs = (c - l) / (h - l).replace(0, np.nan); live = (ibs < .3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean())); dr = c.pct_change()
        on = {'live': live, 'D1': dr <= -0.01, 'D15': dr <= -0.015, 'OR15': live | (dr <= -0.015), 'AND': live & (dr <= -0.005)}[kind].astype(float)
        legs.append(on.shift(1) * dr - on.diff().abs().shift(1).fillna(0) * COST)
    return pd.concat(legs, axis=1).mean(axis=1)
rows = []
for k in ['live','D1','D15','OR15','AND']:
    x = port(k)
    for per, a, b in [('2005-15','2005','2015'), ('2016-26','2016','2026')]:
        rows.append(dict(entry=k, period=per, **stats(x.loc[a:b])))
df = pd.DataFrame(rows); print(df.to_markdown(index=False))
p = df.pivot(index='entry', columns='period', values='sharpe'); print('\nSharpe minus live:'); print((p - p.loc['live']).round(2).to_markdown())
