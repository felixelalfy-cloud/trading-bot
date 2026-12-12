"""PEAD short side, fixed in advance: reaction-day gap <= -5%, close < open (gap not recovered), EPS surprise < 0.
Short at the reaction-day close, cover after 20 / 40 days. Measure -(excess vs SPY) per trade after 0.10% + 0.5%/yr borrow (~0.04%/40d).
Both universes (107 live names = in-sample-ish for the long rule; 246 others = unseen). Quarter-clustered t vs baseline."""
import numpy as np, pandas as pd
A = pd.read_csv('pead_events.csv', parse_dates=['day']); A['u'] = '107 live'
B = pd.read_csv('pead_events_wide.csv', parse_dates=['day']); B['u'] = '246 others'
D = pd.concat([A, B], ignore_index=True)
D['per'] = np.where(D.day.dt.year <= 2012, '2004-12', np.where(D.day.dt.year <= 2019, '2013-19', '2020-26'))
rule = (D.gap <= -5) & (~D.held) & (D.surprise < 0)
rows = []
for H in (20, 40):
    for u in ['107 live', '246 others', 'both']:
        g = D if u == 'both' else D[D.u == u]
        for per in ['2004-12', '2013-19', '2020-26', 'ALL']:
            gg = g if per == 'ALL' else g[g.per == per]
            x = -gg[rule.loc[gg.index]][f'x{H}'] - 0.10 - (0.04 if H == 40 else 0.02)
            base = -gg[f'x{H}'].mean()
            gq = gg.copy(); gq['q'] = gq.day.dt.to_period('Q')
            rq = -gq[rule.loc[gq.index]].groupby('q')[f'x{H}'].mean(); bq = -gq.groupby('q')[f'x{H}'].mean()
            e = (rq - bq.reindex(rq.index)).dropna()
            rows.append(dict(hold=H, universe=u, period=per, n=len(x.dropna()), short_pnl=round(x.mean(), 2),
                             t=round(x.mean() / x.std() * len(x.dropna()) ** .5, 2) if len(x.dropna()) > 2 else None,
                             edge_vs_base=round(x.mean() - base, 2), q_t=round(e.mean() / e.std() * len(e) ** .5, 2) if len(e) > 2 else None))
md = ["# PEAD short side: gap <= -5%, not recovered, EPS miss -> short, % per trade (positive = short made money vs SPY, after costs)\n",
      pd.DataFrame(rows).to_markdown(index=False)]
open('pead_short.md', 'w').write("\n".join(md)); print("\n".join(md))
