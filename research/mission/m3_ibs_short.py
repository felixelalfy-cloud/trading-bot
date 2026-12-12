"""IBS short side (12 Dec 2026, worker): fade bear-market rallies. Short QQQ/SMH/XLK (1/3 each) at the close when IBS > 0.9
AND close < SMA200; cover next close (keep while signal on). Cost 0.03%/side + 0.5%/yr borrow. Variant: any trend.
Pass = alone Sharpe >= 0.8, t >= 2 in both periods, or core (MRD + 0.5 ROT) Sharpe +0.05 in both with a 0.33x sleeve."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK','TLT','IAU'], start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); idx = C.index; COST = 0.0003
def short_leg(down_only):
    legs = []
    for s in ['QQQ','SMH','XLK']:
        c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
        on = (ibs > 0.9) & ((c < c.rolling(200).mean()) if down_only else True)
        on = on.astype(float)
        legs.append(-on.shift(1) * R[s] - on.diff().abs().shift(1).fillna(0) * COST - on.shift(1) * 0.005 / 252)
    return pd.concat(legs, axis=1).mean(axis=1)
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
rows = []
for nm, x in [('short IBS>0.9 below SMA200', short_leg(True)), ('short IBS>0.9 any trend', short_leg(False)), ('core', core),
              ('core + 0.33 short (below SMA200)', core + 0.33 * short_leg(True)), ('core + 0.33 short (any)', core + 0.33 * short_leg(False))]:
    for per, a, b in [('2006-15','2006','2015'), ('2016-26','2016','2026')]:
        rows.append(dict(name=nm, period=per, **stats(x.loc[a:b])))
print(pd.DataFrame(rows).to_markdown(index=False))
