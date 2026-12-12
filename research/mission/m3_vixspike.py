"""VIX-spike reversal sleeve (12 Dec 2026, worker). Rule fixed in advance: if VIX close > 1.2 x its 10-day average, buy QQQ at the close,
hold 5 trading days (re-trigger extends). Alone and as a 0.33 sleeve next to the live core (MRD + 0.5 ROT). 0.03%/side, gross cap 1.9.
Add only if the core's Sharpe rises >= 0.05 in BOTH 2006-15 and 2016-26."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK','TLT','IAU','^VIX'], start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; idx = C['QQQ'].dropna().index; C = C.reindex(idx); H = H.reindex(idx); L = L.reindex(idx)
R = C.pct_change(); COST = 0.0003
v = C['^VIX'].ffill(); trig = v > 1.2 * v.rolling(10).mean()
spike = pd.Series(0.0, idx); cnt = 0
for i, t in enumerate(trig.values):
    if t: cnt = 5
    spike.iloc[i] = 1.0 if cnt > 0 else 0.0
    cnt = max(cnt - 1, 0)
S = spike.shift(1).fillna(0)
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
def run(w):
    g = w.sum(axis=1); w = w.mul((1.9 / g).clip(upper=1.0).fillna(1.0), axis=0)
    return (w * R[w.columns]).sum(axis=1) - w.diff().abs().sum(axis=1).fillna(0) * COST
rows = []
alone = S * R['QQQ'] - S.diff().abs().fillna(0) * COST
R['QQQ2'] = R['QQQ']   # spike sleeve as its own column (QQQ returns)
for nm, x in [('spike sleeve alone', alone), ('core', run(base))] + [(f'core + {k} spike', run(base.assign(QQQ2=S * k))) for k in (0.33, 0.5)]:
    for per, a, b in [('2006-15','2006','2015'), ('2016-26','2016','2026')]:
        rows.append(dict(name=nm, period=per, **stats(x.loc[a:b])))
print(pd.DataFrame(rows).to_markdown(index=False))
print(f"\nspike time in market: {S.loc['2006':].mean()*100:.0f}%; corr spike sleeve vs core: {pd.concat([alone, run(base)], axis=1).loc['2006':].corr().iloc[0,1]:.2f}")
