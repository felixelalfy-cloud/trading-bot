"""Volatility risk premium on paper (12 Dec 2026, worker): hold SVXY (short VIX futures ETF) only in contango.
Rule fixed in advance: at the close, if VIX / VIX3M < 0.95 -> hold SVXY next day, else cash. Cost 0.05%/side.
SVXY was -1x until 27 Feb 2018 and -0.5x after; the test period 2019-26 is the -0.5x era (unseen), 2012-18 includes Feb 2018 (-90% day).
Also: as a 20% sleeve next to the core (MRD + 0.5 ROT). Pass = standalone 2019-26 Sharpe >= 0.8, t >= 2 and core Sharpe up in both periods."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['SVXY','^VIX','^VIX3M','QQQ','SMH','XLK','TLT','IAU'], start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); idx = C['QQQ'].dropna().index; COST = 0.0005
ratio = (C['^VIX'] / C['^VIX3M']).reindex(idx).ffill()
on = (ratio < 0.95).astype(float).shift(1).fillna(0)
rs = R['SVXY'].reindex(idx).fillna(0)
sv = on * rs - on.diff().abs().fillna(0).shift(1).fillna(0) * COST
P = {}
for s in ['QQQ','SMH','XLK']:
    c = C[s].reindex(idx); ibs = (c - L[s].reindex(idx)) / (H[s] - L[s]).reindex(idx).replace(0, np.nan)
    P[s] = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
last = pd.Series(idx, index=idx).groupby(idx.to_period('M')).transform('max') == idx
cc = C[['TLT','IAU']].reindex(idx); mom = cc / cc.shift(126) - 1; tgt = pd.DataFrame(np.nan, index=idx, columns=['TLT','IAU'])
for d in idx[last]:
    mm = mom.loc[d].dropna(); mm = mm[mm > 0]; row = {'TLT': 0.0, 'IAU': 0.0}
    if len(mm): row[mm.idxmax()] = 1.0
    tgt.loc[d] = pd.Series(row)
W = tgt.ffill().fillna(0).shift(1).fillna(0) * 0.5
w = pd.DataFrame({s: P[s] / 3 for s in P}).join(W)
core = (w * R[w.columns].reindex(idx)).sum(axis=1) - w.diff().abs().sum(axis=1).fillna(0) * 0.0003
rows = []
PER = [('2012-18 (-1x era)', '2012', '2018'), ('2019-26 (-0.5x, unseen)', '2019', '2026')]
for nm, x in [('SVXY buy&hold', rs), ('SVXY contango only', sv), ('core MRD+0.5ROT', core),
              ('core + 0.1 SVXY-contango', core + 0.1 * sv), ('core + 0.2 SVXY-contango', core + 0.2 * sv)]:
    for per, a, b in PER:
        rows.append(dict(name=nm, period=per, **stats(x.loc[a:b])))
print(pd.DataFrame(rows).to_markdown(index=False))
x = sv.loc['2012':]; print('\nSVXY contango per year %:'); print((x.groupby(x.index.year).apply(lambda z: (1+z).prod()-1)*100).round(0).to_frame().T.to_markdown())
print(f"\ncorr SVXY-contango vs core (2019-26): {pd.concat([sv, core], axis=1).loc['2019':].corr().iloc[0,1]:.2f}; time in: {on.loc['2019':].mean()*100:.0f}%")
