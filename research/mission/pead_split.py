"""Why is PEAD strong on the 107 live names and weak on 246 others? Split events of the LIVE rule (gap>=5 held surprise>0, 40d)
by the stock's 60-day volatility before the event (terciles over all events) and by universe. Edge = mean(rule) - mean(all events)
in the same universe/period. 0.10% cost already in x40? -> no: raw excess vs SPY, so subtract 0.10 for the rule."""
import numpy as np, pandas as pd
C = pd.read_pickle('/tmp/claude-0/rev_px.pkl'); vol = C.pct_change().rolling(60).std() * np.sqrt(252)
A = pd.read_csv('pead_events.csv', parse_dates=['day']); A['u'] = '107 live'
B = pd.read_csv('pead_events_wide.csv', parse_dates=['day']); B['u'] = '246 others'
D = pd.concat([A, B], ignore_index=True)
D['vol'] = [vol.at[d, s] if s in vol.columns and d in vol.index else np.nan for s, d in zip(D.sym, D.day)]
D = D.dropna(subset=['vol', 'x40'])
D['vt'] = pd.qcut(D.vol, 3, labels=['low vol', 'mid vol', 'high vol'])
D['per'] = np.where(D.day.dt.year <= 2012, '2004-12', np.where(D.day.dt.year <= 2019, '2013-19', '2020-26'))
m = (D.gap >= 5) & D.held & (D.surprise > 0)
rows = []
for (u, vt), g in D.groupby(['u', 'vt'], observed=True):
    mm = m.loc[g.index]
    for per in ['2004-12', '2013-19', '2020-26', 'ALL']:
        gg = g if per == 'ALL' else g[g.per == per]; r = gg[mm.loc[gg.index]].x40 - 0.10
        rows.append(dict(universe=u, vol=vt, period=per, n=len(r), rule=round(r.mean(), 2), base=round(gg.x40.mean(), 2),
                         edge=round(r.mean() - gg.x40.mean(), 2), t=round(r.mean() / r.std() * len(r) ** .5, 2) if len(r) > 2 else None))
T = pd.DataFrame(rows)
md = ["# PEAD live rule split by pre-event 60d volatility tercile and universe (40d excess vs SPY, %)\n",
      f"Vol tercile cut points: {D.vol.quantile([1/3, 2/3]).round(2).tolist()}. Share of rule events per tercile: "
      f"{D[m].groupby(['u','vt'], observed=True).size().to_dict()}\n", T.to_markdown(index=False)]
open('pead_split.md', 'w').write("\n".join(md)); print("\n".join(md))
