"""Multi-asset time-series momentum as a ROT replacement (12 Dec 2026, worker).
TSMOM: at each month-end, for 8 ETFs (SPY EFA EEM TLT IEF GLD DBC UUP) hold those with 12m return > 0 (also 6m tested),
equal weight among winners (long-only, rest cash). Sleeve weight 0.5 next to MRD (lev 1), like live ROT.
Rule: replace ROT only if combo Sharpe beats MRD+0.5 ROT by >= 0.05 in BOTH 2008-15 and 2016-26 (DBC/UUP start 2006-07)."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
U = ['SPY','EFA','EEM','TLT','IEF','GLD','DBC','UUP']
px = yf.download(['QQQ','SMH','XLK','IAU'] + U, start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); idx = C['QQQ'].dropna().index; COST = 0.0003
P = {}
for s in ['QQQ','SMH','XLK']:
    c = C[s].reindex(idx); ibs = (c - L[s].reindex(idx)) / (H[s] - L[s]).reindex(idx).replace(0, np.nan)
    P[s] = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
mrd = pd.DataFrame({s: P[s] / 3 for s in P})
last = pd.Series(idx, index=idx).groupby(idx.to_period('M')).transform('max') == idx
def sleeve(assets, lb, mode):
    cc = C[assets].reindex(idx); mom = cc / cc.shift(lb) - 1; tgt = pd.DataFrame(np.nan, index=idx, columns=assets)
    for d in idx[last]:
        m = mom.loc[d].dropna(); row = pd.Series(0.0, index=assets)
        if mode == 'top1':
            m = m[m > 0]
            if len(m): row[m.idxmax()] = 1.0
        else:
            win = m[m > 0].index
            if len(win): row[win] = 1.0 / len(assets)   # 1/N each (cash for losers)
        tgt.loc[d] = row
    return tgt.ffill().fillna(0).shift(1).fillna(0) * 0.5
def run(w):
    return (w * R[w.columns].reindex(idx)).sum(axis=1) - w.diff().abs().sum(axis=1).fillna(0) * COST
rows = []
cfgs = {'MRD + ROT (live: TLT/IAU top1 126d)': sleeve(['TLT','IAU'], 126, 'top1'),
        'MRD + TSMOM 8 ETFs 252d (1/8 each)': sleeve(U, 252, 'ew'), 'MRD + TSMOM 8 ETFs 126d': sleeve(U, 126, 'ew'),
        'MRD + top1 of 8 ETFs 126d': sleeve(U, 126, 'top1')}
for nm, s in cfgs.items():
    x = run(mrd.join(s))
    for per, a, b in [('2008-15','2008','2015'), ('2016-26','2016','2026')]:
        rows.append(dict(combo=nm, period=per, **stats(x.loc[a:b]), sleeve_gross=round(s.sum(axis=1).loc[a:b].mean(), 2)))
df = pd.DataFrame(rows); print(df.to_markdown(index=False))
p = df.pivot(index='combo', columns='period', values='sharpe'); b = p.loc['MRD + ROT (live: TLT/IAU top1 126d)']
print('\nSharpe minus live:'); print((p - b).round(2).to_markdown())
