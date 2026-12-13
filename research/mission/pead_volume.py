"""PEAD x abnormal volume on the reaction day (13 Dec 2026, worker). Attention theory (DellaVigna-Pollet; Hirshleifer):
more attention on the announcement -> faster price discovery -> LESS drift. Abnormal volume = reaction-day volume / mean volume
of the 20 days before. Events = live rule (gap >= 5%, held, surprise > 0) on live 107 and wide (unseen) names, 2006-26.
Outcome: x40 (40-day excess vs SPY, from the event files). Pre-registered: low-volume tercile minus high-volume tercile > 0
with t >= 2 in both halves (2006-15 / 2016-26) on both sets -> would justify a sizing tilt."""
import numpy as np, pandas as pd
raw = pd.read_pickle('/tmp/claude-0/long_px.pkl'); V = raw['Volume']
rows = []
for nm, f in [('live107', 'pead_events.csv'), ('wide', 'pead_events_wide.csv')]:
    e = pd.read_csv(f, parse_dates=['day']); e = e[(e.gap >= 5) & e.held & (e.surprise > 0)].dropna(subset=['x40'])
    e = e[(e.day >= '2006-01-01') & e.sym.isin(V.columns)].copy()
    av = []
    for r in e.itertuples():
        v = V[r.sym]; i = v.index.searchsorted(r.day)
        if i < 21 or i >= len(v) or v.index[i] != r.day: av.append(np.nan); continue
        base = v.iloc[i - 20:i].mean(); av.append(v.iloc[i] / base if base > 0 else np.nan)
    e['av'] = av; e = e.dropna(subset=['av'])
    for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
        x = e[(e.day >= a) & (e.day <= b + '-12-31')].copy()
        x['t3'] = pd.qcut(x.av.rank(method='first'), 3, labels=['low', 'mid', 'high'])
        lo, hi = x[x.t3 == 'low'].x40, x[x.t3 == 'high'].x40
        q = x.assign(qtr=x.day.dt.to_period('Q')).groupby('qtr').apply(lambda d: d[d.t3 == 'low'].x40.mean() - d[d.t3 == 'high'].x40.mean()).dropna()
        rows.append(dict(set=nm, period=per, n=len(x), med_abn_vol=round(x.av.median(), 1), low_x40=round(lo.mean(), 2), mid_x40=round(x[x.t3 == 'mid'].x40.mean(), 2),
                         high_x40=round(hi.mean(), 2), t_low_minus_high=round((lo.mean() - hi.mean()) / np.sqrt(lo.var() / len(lo) + hi.var() / len(hi)), 2),
                         t_clustered=round(q.mean() / q.std() * np.sqrt(len(q)), 2)))
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
open('pead_volume.md', 'w').write('# PEAD x abnormal volume (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
