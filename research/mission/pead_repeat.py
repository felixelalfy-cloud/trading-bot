"""Earnings repeat: does LAST quarter's surprise predict the NEXT announcement's gap? (13 Dec 2026, worker)
Bernard-Thomas: part of PEAD lands at the next announcement. Trade idea: hold over the next report when the prior
surprise was big. Outcome = next event's reaction gap (%, raw; gap column of the event files).
Groups fixed in advance: prior surprise quintiles by period. Sets: live 107 (pead_events.csv), unseen wide (pead_events_wide.csv),
mid caps (pead_events_mid.csv). Halves 2004-14 / 2015-26. Pass = top-minus-all t >= 2 in both halves on live AND unseen."""
import numpy as np, pandas as pd
rows = []
for name, f in [('live107', 'pead_events.csv'), ('wide', 'pead_events_wide.csv'), ('mid', 'pead_events_mid.csv')]:
    e = pd.read_csv(f, parse_dates=['day']).dropna(subset=['surprise', 'gap']).sort_values(['sym', 'day'])
    e['prev'] = e.groupby('sym')['surprise'].shift(1)
    e['gapd'] = (e['day'] - e.groupby('sym')['day'].shift(1)).dt.days
    e = e[(e['gapd'] > 45) & (e['gapd'] < 140)].dropna(subset=['prev'])
    for per, a, b in [('2004-14', '2004', '2014'), ('2015-26', '2015', '2026')]:
        x = e[(e.day >= a) & (e.day <= b + '-12-31')].copy()
        x['q'] = pd.qcut(x['prev'].rank(method='first'), 5, labels=False)
        top = x[x.q == 4]['gap']; bot = x[x.q == 0]['gap']; al = x['gap']
        t_top = (top.mean() - al.mean()) / (top.std() / np.sqrt(len(top)))
        # cluster by quarter to respect cross-correlation
        x['qtr'] = x.day.dt.to_period('Q'); g = x.groupby('qtr').apply(lambda d: d[d.q == 4]['gap'].mean() - d['gap'].mean()).dropna()
        tq = g.mean() / (g.std() / np.sqrt(len(g)))
        rows.append(dict(set=name, period=per, n=len(x), all_gap=round(al.mean(), 2), top_gap=round(top.mean(), 2), bot_gap=round(bot.mean(), 2),
                         t_top_vs_all=round(t_top, 2), t_clustered=round(tq, 2), top_hit=round((top > 0).mean(), 2)))
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
open('pead_repeat.md', 'w').write('# Earnings repeat (prior surprise -> next gap) 13 Dec 2026\n\n' + __doc__ + '\n\n' + o + '\n')
