"""17 Dec 2026 (worker, run N): which part of 'strong' carries PEAD? Long history from the original research files
(pead_events.csv = live 107 names, pead_events_wide.csv = 239 peadw names; Yahoo surprises, gap in %, held flag, x40 = 40-day excess %).
Live rule events: gap >= 5, held, surprise > 0. Groups: A gap >= 10; B gap 5-10 & surprise >= 10; W gap 5-10 & surprise < 10.
Per period 2004-12 / 2013-19 / 2020-26, mean x40 (gross), t clustered by month."""
import pandas as pd, numpy as np
out = []
for f, lab in [('pead_events.csv', 'pead'), ('pead_events_wide.csv', 'peadw')]:
    X = pd.read_csv(f); X['day'] = pd.to_datetime(X.day)
    X = X[(X.gap >= 5) & (X.held == True) & (X.surprise > 0)].dropna(subset=['x40'])
    X['grp'] = np.where(X.gap >= 10, 'A gap>=10', np.where(X.surprise >= 10, 'B gap5-10 sp>=10', 'W weak'))
    X['m'] = X.day.dt.to_period('M')
    for per, a, b in [('2004-12', '2004', '2012'), ('2013-19', '2013', '2019'), ('2020-26', '2020', '2026')]:
        x = X[(X.day >= a) & (X.day <= b + '-12-31')]
        for g in ['A gap>=10', 'B gap5-10 sp>=10', 'W weak']:
            y = x[x.grp == g]
            if len(y) < 5: out.append(dict(list=lab, period=per, group=g, n=len(y))); continue
            mm = y.groupby('m').x40.mean()
            out.append(dict(list=lab, period=per, group=g, n=len(y), x40_pct=round(y.x40.mean(), 2), median=round(y.x40.median(), 2),
                            t=round(mm.mean() / mm.std() * len(mm) ** .5, 2) if len(mm) > 2 else None))
T = pd.DataFrame(out); print(T.to_string())
open('pead_gap10_long.md', 'w').write('# PEAD: big gap vs big surprise vs weak, long history (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
