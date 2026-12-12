"""Engine-faithful version of the bond/gold rotation sleeve ('rot') before it goes on paper.
Decision at the close of the LAST trading day of each month (engine: 15:50): mom = close / close 126 trading days ago - 1
for TLT and IAU (IAU instead of GLD so it never clashes with the GLD TOM sleeve). Hold the best one if mom > 0, else cash.
Weight w of equity. Next to the live engine (MRD 1/3 x3 + GLD TOM 0.33), cost 0.03%/side. Periods 2006-15 (IAU from 2005) / 2016-26."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats, alpha
px = yf.download(['QQQ','SMH','XLK','TLT','GLD','IAU'], start='2003-01-01', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); COST = 0.0003; idx = C.index
legs = []
for s in ['QQQ','SMH','XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    pos = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
    legs.append(pos * R[s] - pos.diff().abs().fillna(0) * COST)
mrd = pd.concat(legs, axis=1).mean(axis=1)
last = pd.Series(idx, index=idx).groupby(idx.to_period('M')).transform('max') == idx      # last trading day of month
# TOM GLD: enter close of last day, exit close of 3rd day next month (held days 1..3)
tpos = pd.Series(0.0, index=idx); li = np.where(last)[0]
for i in li: tpos.iloc[i+1:i+4] = 1.0
tom = tpos * R['GLD'] - tpos.diff().abs().fillna(0) * COST
def rot(lb=126, assets=('TLT','IAU')):
    mom = C[list(assets)] / C[list(assets)].shift(lb) - 1
    tgt = pd.DataFrame(np.nan, index=idx, columns=list(assets))
    for d in idx[last]:
        m = mom.loc[d].dropna(); m = m[m > 0]
        row = {a: 0.0 for a in assets}
        if len(m): row[m.idxmax()] = 1.0
        tgt.loc[d] = pd.Series(row)
    W = tgt.ffill().fillna(0).shift(1).fillna(0)
    return (W * R[list(assets)]).sum(axis=1) - W.diff().abs().sum(axis=1).fillna(0) * COST, W
q = R['QQQ']; rows = []
eng = mrd + 0.33 * tom
for lb in (63, 126, 189, 252):
    rr, W = rot(lb)
    for w in (0.33, 0.5):
        for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
            x = (eng + w * rr).loc[a:b]; s = stats(x)
            rows.append(dict(lookback=lb, w=w, period=per, **s, **alpha(x, q.loc[a:b])))
base = []
for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
    for nm, x in [('engine now (MRD+TOM)', eng), ('rot alone 126', rot(126)[0]), ('QQQ', q)]:
        base.append(dict(name=nm, period=per, **stats(x.loc[a:b]), **alpha(x.loc[a:b], q.loc[a:b])))
rr, W = rot(126)
yr = pd.DataFrame({k: v.loc['2006':].groupby(v.loc['2006':].index.year).apply(lambda z: (1+z).prod()-1)*100 for k, v in
                   [('engine now', eng), ('rot126', rr), ('engine+0.5 rot', eng + 0.5*rr), ('QQQ', q)]}).round(1)
held = W.loc['2006':]; share = {a: f"{(held[a] > 0).mean()*100:.0f}%" for a in W.columns}
out = ["# Engine-faithful 'rot' sleeve (TLT/IAU best 126d momentum > 0, month-end close) next to the live engine\n",
       "## Baselines\n", pd.DataFrame(base).to_markdown(index=False),
       "\n## Engine + rot (lookback grid, weight)\n", pd.DataFrame(rows).to_markdown(index=False),
       f"\n\nrot126 time in TLT/IAU: {share}; switches per year: {(W.diff().abs().sum(axis=1) > 0).loc['2006':].sum() / 21:.1f}\n",
       "## Per year %\n", yr.T.to_markdown()]
open('m3_rot_engine.md', 'w').write("\n".join(out)); print("\n".join(out))
