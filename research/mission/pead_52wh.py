"""PEAD x 52-week high (13 Dec 2026, worker). Pre-registered: live-rule events (gap>=5, held, surprise>0) split by
reaction-day close / max close of the prior 252 days: NEAR (>= 0.95, incl. new highs) vs FAR (< 0.95).
Idea (George-Hwang + anchoring): good news near the 52w high is under-reacted more. Three event sets:
live 107 (pead_events.csv), unseen 246 large (pead_events_wide.csv), mid caps 394 (pead_events_mid.csv). 40d excess vs SPY."""
import numpy as np, pandas as pd, yfinance as yf
sets = {'live107': 'pead_events.csv', 'wide246': 'pead_events_wide.csv', 'mid394': 'pead_events_mid.csv'}
out = []
for nm, f in sets.items():
    D = pd.read_csv(f, parse_dates=['day'])
    D = D[(D.gap >= 5) & (D.held.astype(str) == 'True') & (D.surprise > 0)].copy()
    px = yf.download(sorted(D.sym.unique()), start='2002-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
    hi = px.rolling(252, min_periods=200).max().shift(1)
    D['ratio'] = [px.at[d, s] / hi.at[d, s] if (s in px and d in px.index and np.isfinite(hi.at[d, s])) else np.nan for s, d in zip(D.sym, D.day)]
    D = D.dropna(subset=['ratio', 'x40']); D['near'] = D.ratio >= 0.95
    for per, a, b in [('2004-12', '2004', '2012'), ('2013-19', '2013', '2019'), ('2020-26', '2020', '2026')]:
        x = D[(D.day >= a) & (D.day <= b + '-12-31')]
        n1, n0 = x[x.near].x40, x[~x.near].x40
        t = (n1.mean() - n0.mean()) / np.sqrt(n1.var() / len(n1) + n0.var() / len(n0)) if len(n1) > 2 and len(n0) > 2 else np.nan
        out.append(dict(set=nm, period=per, n_near=len(n1), near=round(n1.mean(), 2), n_far=len(n0), far=round(n0.mean(), 2), diff_t=round(t, 2)))
o = pd.DataFrame(out).to_markdown(index=False); print(o)
open('pead_52wh.md', 'w').write('# PEAD near vs far from the 52-week high (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
