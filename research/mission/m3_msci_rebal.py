"""MSCI quarterly index review (effective at the close of the last business day of Feb/May/Aug/Nov) (12 Dec 2026, worker).
Idea: passive flows at that close push prices of emerging/international ETFs; reversal the next day, drift in the days before.
Windows: days -3..-1 before, rebalance day 0, day +1 after. EEM / EFA / VWO / ACWI vs other days. 2005-15 / 2016-26.
Pass = same sign |t| >= 2 both and > 6 bp."""
import numpy as np, pandas as pd, yfinance as yf
px = yf.download(['EEM', 'EFA', 'VWO', 'ACWI'], start='2004-12-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
idx = px.index; ym = idx.to_period('M')
last = pd.Series(idx, index=idx).groupby(ym).transform('max') == idx
reb = idx[last & idx.month.isin([2, 5, 8, 11])]
pos = {d: i for i, d in enumerate(idx)}
win = {'days -3..-1': [], 'day 0': [], 'day +1': []}
for d in reb:
    i = pos[d]
    win['days -3..-1'] += [idx[j] for j in range(i - 3, i) if j >= 0]; win['day 0'].append(d)
    if i + 1 < len(idx): win['day +1'].append(idx[i + 1])
rows = []
for s in ['EEM', 'EFA', 'VWO', 'ACWI']:
    r = px[s].pct_change()
    for per, a, b in [('2005-15', '2005', '2015'), ('2016-26', '2016', '2026')]:
        x = r.loc[a:b].dropna()
        for k, ds in win.items():
            m = x.index.isin(ds); i_, o = x[m], x[~m]
            if len(i_) < 10: continue
            se = np.sqrt(i_.var() / len(i_) + o.var() / len(o))
            rows.append(dict(sym=s, per=per, window=k, n=len(i_), bp=round(i_.mean() * 1e4, 1), other_bp=round(o.mean() * 1e4, 1), diff_t=round((i_.mean() - o.mean()) / se, 2)))
t = pd.DataFrame(rows); print(t.pivot_table(index=['window', 'sym'], columns='per', values='diff_t').to_markdown())
print(); print(t.pivot_table(index=['window', 'sym'], columns='per', values='bp').to_markdown())
