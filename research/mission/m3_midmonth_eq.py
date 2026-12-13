"""Mid-month payday flow in equities (13 Dec 2026, worker). Semi-monthly payroll -> 401k contributions around the 15th
(and 1st, = TOM, tested). Day k relative to the first trading day on/after the 15th, k=-3..+3, SPY/QQQ/IWM.
Halves 1994-2009 / 2010-26 (QQQ from 1999). Pass = same sign, |t| >= 2 both halves for a 2-3 day window."""
import numpy as np, pandas as pd, yfinance as yf
r = yf.download(['SPY','QQQ','IWM'], start='1993-02-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].pct_change()
idx = r.index; k = pd.Series(np.nan, index=idx)
for (y, m), g in pd.Series(idx, index=idx).groupby([idx.year, idx.month]):
    d = g[g.dt.day >= 15]
    if len(d) == 0: continue
    i0 = idx.get_loc(d.iloc[0])
    for j in range(-3, 4):
        if 0 <= i0 + j < len(idx): k.iloc[i0 + j] = j
rows = []
for s in ['SPY', 'QQQ', 'IWM']:
    for per, a, b in [('1994-2009', '1994', '2009'), ('2010-26', '2010', '2026')]:
        x = r[s].loc[a:b].dropna(); kk = k.reindex(x.index)
        for nm, sel in [('k=-1', kk == -1), ('k=0', kk == 0), ('k=+1', kk == 1), ('k=-2..0', kk.between(-2, 0)), ('k=0..+2', kk.between(0, 2))]:
            a1, b1 = x[sel], x[~sel]
            t = (a1.mean() - b1.mean()) / np.sqrt(a1.var() / len(a1) + b1.var() / len(b1))
            rows.append(dict(sym=s, period=per, window=nm, n=len(a1), bp_day=round(a1.mean() * 1e4, 1), other=round(b1.mean() * 1e4, 1), t=round(t, 2)))
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
open('m3_midmonth_eq.md', 'w').write('# Mid-month payday window in equities (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
