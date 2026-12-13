"""Month-end window (last 3 trading days) in high-yield / EM / muni bond ETFs (13 Dec 2026, worker).
HYG JNK EMB MUB BKLN vs other days; halves 2008-16 / 2017-26. As add-on: is it > the +0.05 Sharpe rule? Only checked if both halves t >= 2."""
import numpy as np, pandas as pd, yfinance as yf
U = ['HYG','JNK','EMB','MUB','BKLN','VGLT']
px = yf.download(U, start='2007-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']; r = px.pct_change()
idx = r.index; pos = pd.Series(idx, index=idx).groupby([idx.year, idx.month]).transform(lambda g: np.arange(len(g))[::-1])
win = pos < 3; rows = []
for s in U:
    for per, a, b in [('2008-16', '2008', '2016'), ('2017-26', '2017', '2026')]:
        x = r[s].loc[a:b].dropna(); w = win.reindex(x.index)
        a1, b1 = x[w], x[~w]; t = (a1.mean() - b1.mean()) / np.sqrt(a1.var() / len(a1) + b1.var() / len(b1))
        rows.append(dict(sym=s, period=per, win_bp=round(a1.mean() * 1e4, 1), other_bp=round(b1.mean() * 1e4, 1), t=round(t, 2), corr_with_VGLT_window=round(r.loc[a:b][w.reindex(r.loc[a:b].index).fillna(False)][[s, 'VGLT']].corr().iloc[0, 1], 2)))
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
open('m3_tme_hy.md', 'w').write('# Month-end window in HY/EM/muni bond ETFs (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
