"""13 Dec 2026 (worker run E): PEAD x analyst reaction. Among events where the live rule fires (gap>=5, held, beat), do events with a
broker UPGRADE (or a downgrade) on the reaction day (NY time < 15:30, i.e. known at the 15:50 decision) drift more over 40 days?
Split fixed in advance: up>=1 & down==0 / none / down>=1. Event files 2012-26 (analyst data start). Clustered by quarter."""
import os, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
P = pd.concat([pd.read_csv(os.path.join(H, 'pead_events.csv')).assign(u='live'),
               pd.read_csv(os.path.join(H, 'pead_events_wide.csv')).assign(u='wide')], ignore_index=True)
P['day'] = pd.to_datetime(P.day); P = P[(P.day >= '2012-03-01') & (P.gap >= 5) & P.held.astype(bool) & (P.surprise > 0)].dropna(subset=['x40'])
A = pd.read_csv(os.path.join(H, 'analyst_events.csv.gz'), parse_dates=['ts'])
ny = A.ts.dt.tz_localize('UTC').dt.tz_convert('America/New_York')
A['d'] = ny.dt.tz_localize(None).dt.normalize(); A['m'] = ny.dt.hour * 60 + ny.dt.minute
# known by 15:50 on the reaction day: same day before 15:30, or the evening/night before (after the previous close)
A['kd'] = np.where(A.m < 15 * 60 + 30, A.d, A.d + pd.Timedelta(days=1))
A['kd'] = pd.to_datetime(A.kd)
cnt = A[A.Action.isin(['up', 'down'])].groupby(['sym', 'kd', 'Action']).size().unstack(fill_value=0)
def lab(r):
    k = (r.sym, r.day)
    up = cnt.loc[k, 'up'] if k in cnt.index else 0; dn = cnt.loc[k, 'down'] if k in cnt.index else 0
    return 'down>=1' if dn else ('up>=1' if up else 'none')
P['grp'] = [lab(r) for r in P.itertuples()]
P['per'] = np.where(P.day < '2019-07-01', '2012-19H1', '2019H2-26'); P['q'] = P.day.dt.to_period('Q')
out = ['# PEAD (rule fired) x same-day analyst rating change, 2012-26\n', 'x40 = 40-day excess vs SPY (event files, before cost). diff t = up>=1 minus none, quarter-clustered via per-quarter means.\n',
       '| universe | period | none n / x40 | up>=1 n / x40 | down>=1 n / x40 | up-none diff | t |', '|---|---|---|---|---|---|---|']
for u in ('live', 'wide'):
    for p in ('2012-19H1', '2019H2-26'):
        g = P[(P.u == u) & (P.per == p)]
        s = {k: g[g.grp == k].x40 for k in ('none', 'up>=1', 'down>=1')}
        qa = g[g.grp == 'up>=1'].groupby('q').x40.mean(); qb = g[g.grp == 'none'].groupby('q').x40.mean()
        d = (qa - qb).dropna(); t = d.mean() / (d.std() / np.sqrt(len(d))) if len(d) > 2 else np.nan
        out.append(f"| {u} | {p} | {len(s['none'])} / {s['none'].mean():+.2f} | {len(s['up>=1'])} / {s['up>=1'].mean():+.2f} | {len(s['down>=1'])} / {s['down>=1'].mean():+.2f} | {s['up>=1'].mean() - s['none'].mean():+.2f} | {t:.2f} |")
txt = '\n'.join(out); print(txt); open(os.path.join(H, 'pead_analyst.md'), 'w').write(txt + '\n')
