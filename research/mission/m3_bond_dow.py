"""13 Dec 2026 (worker): day-of-week effect in Treasury yields (FRED DGS10/DGS30 daily changes, 1986-2026, excluding the
tme (last 3 days) and auct windows so we do not re-find known effects). Per weekday mean bp change vs other weekdays, 4 periods."""
import pandas as pd, numpy as np
def fred(n): return pd.to_numeric(pd.read_csv(f'fred_{n}.csv', index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
A = pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date)
rows = []
for n in ['DGS10', 'DGS30']:
    y = fred(n); y = y[y.index >= '1986-01-01']; d = y.diff() * 100; ix = d.index
    excl = pd.Series(False, ix)
    for _, g in pd.Series(ix, ix).groupby([ix.year, ix.month]): excl.loc[g.iloc[-3:]] = True
    for a in A:
        i = ix.searchsorted(a)
        if i < len(ix): excl.iloc[max(0, i - 4):i + 1] = True
    d = d[~excl].dropna()
    for a, b in [('1986', '1995'), ('1996', '2005'), ('2006', '2015'), ('2016', '2026')]:
        x = d.loc[a:b]
        for wd, nm in enumerate(['Mon', 'Tue', 'Wed', 'Thu', 'Fri']):
            on, off = x[x.index.dayofweek == wd], x[x.index.dayofweek != wd]
            t = (on.mean() - off.mean()) / np.sqrt(on.var() / len(on) + off.var() / len(off))
            rows.append(dict(yld=n, period=f'{a}-{b}', day=nm, n=len(on), mean_bp=round(on.mean(), 2), other_bp=round(off.mean(), 2), t=round(t, 2)))
D = pd.DataFrame(rows)
P = D.pivot_table(index=['yld', 'day'], columns='period', values='t'); print(P.to_string())
open('m3_bond_dow.md', 'w').write("# Day-of-week in Treasury yields, tme/auct windows removed (13 Dec 2026)\n\nt of weekday vs other days (negative = yields fall = bonds up).\n\n" + P.to_markdown() + "\n\n" + D.to_markdown(index=False) + "\n")
