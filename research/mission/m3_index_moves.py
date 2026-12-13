"""S&P 400 index changes 2012-26 (Wikipedia changes table, 'Market capitalization change' rows only) - 13 Dec 2026, worker.
Groups: ADD (added to 400; includes demotions from the 500), DEL->500 (removed from 400 and now in S&P 500 = promotion),
DEL->down (removed, not in S&P 500 now = demoted to 600 or later gone). Day 0 = effective date in the table.
Excess vs SPY, cumulative, windows: -5..-1, 0..+19, 0..+59 (entry close of day 0 -> exit close of day h).
Caveats: names with no Yahoo history (acquired/delisted) drop out -> survivorship bias UP for DEL->down."""
import re, numpy as np, pandas as pd, yfinance as yf
c = pd.read_html('/tmp/claude-0/sp400_keep.html')[1]; c.columns = ['date', 'add', 'add_name', 'rem', 'rem_name', 'reason']
c = c[c.reason.str.contains('Market capitalization', na=False)].copy(); c['date'] = pd.to_datetime(c.date, errors='coerce')
sp5 = pd.read_html('/tmp/claude-0/sp500.html')[0]; in500 = set(sp5.Symbol.str.replace('.', '-'))
ev = []
for _, r in c.iterrows():
    if isinstance(r['add'], str): ev.append((r['add'].replace('.', '-'), r.date, 'ADD'))
    if isinstance(r['rem'], str): ev.append((r['rem'].replace('.', '-'), r.date, 'DEL->500' if r['rem'].replace('.', '-') in in500 else 'DEL->down'))
E = pd.DataFrame(ev, columns=['sym', 'date', 'grp']).dropna()
syms = sorted(set(E.sym))
px = yf.download(syms + ['SPY'], start='2011-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
idx = px.index; spy = px['SPY']; rows = []
for _, e in E.iterrows():
    if e.sym not in px or px[e.sym].dropna().empty: continue
    i0 = idx.searchsorted(e.date)
    if i0 < 6 or i0 >= len(idx): continue
    s = px[e.sym]
    def ex(a, b):
        if b >= len(idx) or not (np.isfinite(s.iloc[a]) and np.isfinite(s.iloc[b])): return np.nan
        return ((s.iloc[b] / s.iloc[a] - 1) - (spy.iloc[b] / spy.iloc[a] - 1)) * 100
    rows.append(dict(sym=e.sym, date=idx[i0], grp=e.grp, pre=ex(i0 - 6, i0 - 1), d0=ex(i0 - 1, i0), p20=ex(i0, i0 + 20), p60=ex(i0, i0 + 60)))
D = pd.DataFrame(rows); D.to_csv('index_moves_400.csv', index=False)
out = []
for g in ['ADD', 'DEL->500', 'DEL->down']:
    for per, a, b in [('2012-18', '2012', '2018'), ('2019-26', '2019', '2026')]:
        x = D[(D.grp == g) & (D.date >= a) & (D.date <= b + '-12-31')]
        row = dict(grp=g, period=per, n=len(x))
        for k in ['pre', 'd0', 'p20', 'p60']:
            v = x[k].dropna(); row[k] = f"{v.mean():+.2f} (t {v.mean() / v.std() * len(v) ** .5:.1f})" if len(v) > 2 else '-'
        out.append(row)
o = pd.DataFrame(out).to_markdown(index=False); print(o); print(D.groupby('grp').size())
open('m3_index_moves.md', 'w').write('# S&P 400 index moves, excess vs SPY in % (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
