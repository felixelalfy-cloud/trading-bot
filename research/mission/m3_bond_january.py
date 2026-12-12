"""Bond yields in the first 5 trading days of January / of each quarter (12 Dec 2026, worker). Idea: new-year/new-quarter
allocation flows into bonds (pension rebalancing, coupon reinvestment) push yields down early in the period.
FRED DGS10 / DGS30, 1986-2005 vs 2006-2026; compare with all other 5-day yield changes (non-overlapping by month).
Pass = same sign, t <= -2 both eras."""
import numpy as np, pandas as pd
rows = []
for n in ['DGS10', 'DGS30']:
    y = pd.to_numeric(pd.read_csv(f'fred_{n}.csv', index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
    y = y[y.index >= '1986-01-01']; ix = y.index
    for lab, months in [('January first 5', [1]), ('quarter-start first 5', [1, 4, 7, 10]), ('other month-start first 5', [2, 3, 5, 6, 8, 9, 11, 12])]:
        for per, a, b in [('1986-05', 1986, 2005), ('2006-26', 2006, 2026)]:
            ev = []
            for (yr, mo), g in pd.Series(ix, ix).groupby([ix.year, ix.month]):
                if not (a <= yr <= b) or mo not in months or len(g) < 6: continue
                i0 = ix.get_loc(g.iloc[0])
                if i0 == 0: continue
                ev.append((y.iloc[i0 + 4] - y.iloc[i0 - 1]) * 100)       # change from last close of prior month to day 5
            ev = pd.Series(ev)
            rows.append(dict(yld=n, window=lab, per=per, n=len(ev), mean_bp=round(ev.mean(), 2), t=round(ev.mean() / ev.std() * np.sqrt(len(ev)), 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
