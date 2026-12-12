"""MRD edge over time (12 Dec 2026, worker): per-year Sharpe and alpha vs QQQ of the live MRD rule 2000-2026 (0.03%/side),
plus rolling 3-year Sharpe. Is the edge fading lately?"""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2
px = yf.download(['QQQ','SMH','XLK'], start='1998-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; COST = 0.0003
legs = []
for s in ['QQQ','SMH','XLK']:
    c = C[s].dropna(); h, l = H[s].reindex(c.index), L[s].reindex(c.index)
    ibs = (c - l) / (h - l).replace(0, np.nan)
    on = ((ibs < .3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float)
    legs.append(on.shift(1) * c.pct_change() - on.diff().abs().shift(1).fillna(0) * COST)
x = pd.concat(legs, axis=1, sort=True).mean(axis=1, skipna=True).fillna(0).loc['2000':]
q = C['QQQ'].pct_change().reindex(x.index)
rows = []
for y, g in x.groupby(x.index.year):
    qq = q.loc[g.index]; b = np.cov(g, qq)[0, 1] / qq.var()
    rows.append(dict(year=y, mrd_pct=round(((1+g).prod()-1)*100, 1), sharpe=round(g.mean()/g.std()*np.sqrt(252), 2),
                     qqq_pct=round(((1+qq).prod()-1)*100, 1), alpha_pct=round((g.mean() - b*qq.mean())*252*100, 1)))
df = pd.DataFrame(rows); print(df.to_markdown(index=False))
roll = x.rolling(756).apply(lambda z: z.mean()/z.std()*np.sqrt(252), raw=True)
print('\nrolling 3y Sharpe at year ends:'); print(roll.groupby(roll.index.year).last().round(2).to_frame('roll3y').T.to_markdown())
