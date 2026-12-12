"""13 Dec 2026 (worker): is the month-end bond effect (tme) weaker when yields are trending up (like 2026)? Last-3-day change
of the 5y and 10y yield (FRED) minus the average other 3-day change, split by the 63-day yield change before the window
(rising vs falling) and by yield level vs its 1y mean. 1986-2005 / 2006-26. A filter needs the same split in both eras."""
import pandas as pd, numpy as np
rows = []
for n in ['DGS5', 'DGS10']:
    y = pd.to_numeric(pd.read_csv(f'fred_{n}.csv', index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna(); y = y[y.index >= '1985-01-01']
    ix = y.index; ev = []
    for _, d in pd.Series(ix, ix).groupby([ix.year, ix.month]):
        if len(d) < 10: continue
        e, x = ix.get_loc(d.iloc[-4]), ix.get_loc(d.iloc[-1])
        if e < 260: continue
        ev.append(dict(dt=ix[e], ch=(y.iloc[x] - y.iloc[e]) * 100, trend=(y.iloc[e] - y.iloc[e - 63]) * 100, lvl=y.iloc[e] - y.iloc[e - 252:e].mean()))
    E = pd.DataFrame(ev).set_index('dt')
    for a, b in [('1986', '2005'), ('2006', '2026')]:
        e = E.loc[a:b]
        for name, m in [('yields rising 3m', e.trend > 0), ('yields falling 3m', e.trend <= 0), ('level above 1y mean', e.lvl > 0), ('level below 1y mean', e.lvl <= 0)]:
            x = e[m].ch
            rows.append(dict(yld=n, period=f'{a}-{b}', split=name, n=len(x), mean_bp=round(x.mean(), 2), t=round(x.mean() / x.std() * np.sqrt(len(x)), 2)))
D = pd.DataFrame(rows); print(D.to_string())
open('m3_tme_regime.md', 'w').write("# tme by yield regime (13 Dec 2026)\n\nLast-3-day yield change (bp; negative = bonds up = tme wins).\n\n" + D.to_markdown(index=False) + "\n")
