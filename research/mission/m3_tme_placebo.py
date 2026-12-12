"""13 Dec 2026 (worker): placebo test for tme. For every fixed 3-day window position in the month (trading-day k..k+2 counted
from the month start, k = 1..15, and the last-3 window), the mean 5y/10y yield change and t over 1986-2026. Is 'last 3 days'
an outlier among all window positions (data-mining check: how many positions look as good)?"""
import pandas as pd, numpy as np
rows = []
for n in ['DGS5', 'DGS10']:
    y = pd.to_numeric(pd.read_csv(f'fred_{n}.csv', index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna(); y = y[y.index >= '1986-01-01']
    ix = y.index; d = y.diff() * 100
    for lab in ['last3'] + [f'k{k}' for k in range(1, 16)] + ['last6-4']:
        ch = []
        for _, g in pd.Series(ix, ix).groupby([ix.year, ix.month]):
            if len(g) < 18: continue
            if lab == 'last3': days = g.iloc[-3:]
            elif lab == 'last6-4': days = g.iloc[-6:-3]
            else: k = int(lab[1:]); days = g.iloc[k - 1:k + 2]
            ch.append(d.loc[days].sum())
        ch = pd.Series(ch).dropna()
        rows.append(dict(yld=n, window=lab, n=len(ch), mean_bp=round(ch.mean(), 2), t=round(ch.mean() / ch.std() * np.sqrt(len(ch)), 2)))
D = pd.DataFrame(rows)
for n in ['DGS5', 'DGS10']:
    x = D[D.yld == n].sort_values('t'); print(x.head(5).to_string()); print('rank of last3 by t:', list(x.window).index('last3') + 1, 'of', len(x))
open('m3_tme_placebo.md', 'w').write("# tme placebo: every 3-day window position in the month, 1986-2026 (13 Dec 2026)\n\n" + D.to_markdown(index=False) + "\n")
