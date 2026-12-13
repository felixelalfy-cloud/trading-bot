"""Turn-of-month window (last day + first 3 days) on assets not tested before: EFA EEM EWJ EWG IWM GLD SLV USO DBC VNQ XLE XLF
(13 Dec 2026, worker). Halves 2004-14 / 2015-26. Pass = same sign, t >= 2 both halves."""
import numpy as np, pandas as pd, yfinance as yf
U = ['EFA','EEM','EWJ','EWG','IWM','GLD','SLV','USO','DBC','VNQ','XLE','XLF']
r = yf.download(U, start='2003-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].pct_change()
idx = r.index; g = pd.Series(idx, index=idx).groupby([idx.year, idx.month])
fwd = g.transform(lambda x: np.arange(len(x))); back = g.transform(lambda x: np.arange(len(x))[::-1])
win = (back == 0) | (fwd <= 2); rows = []
for s in U:
    for per, a, b in [('2004-14', '2004', '2014'), ('2015-26', '2015', '2026')]:
        x = r[s].loc[a:b].dropna(); w = win.reindex(x.index); a1, b1 = x[w], x[~w]
        t = (a1.mean() - b1.mean()) / np.sqrt(a1.var() / len(a1) + b1.var() / len(b1))
        rows.append(dict(sym=s, period=per, tom_bp=round(a1.mean() * 1e4, 1), other_bp=round(b1.mean() * 1e4, 1), t=round(t, 2)))
D = pd.DataFrame(rows); o = D.to_markdown(index=False); print(o)
p = D.pivot(index='sym', columns='period', values='t'); print('both t>=2:', list(p[(p.min(axis=1) >= 2)].index))
open('m3_tom_wide.md', 'w').write('# Turn-of-month on 12 more assets (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
