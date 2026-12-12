"""Earnings-announcement premium (12 Dec 2026, worker): stocks tend to rise INTO their earnings (Frazzini-Lamont).
Rule fixed in advance: buy at the close 6 trading days before the reaction day, sell at the close 2 days before the reaction day
(i.e. out before the announcement; no earnings risk). Excess vs SPY, cost 0.10% round trip. Universes: 107 live names and 239 unseen.
Periods 2004-12 / 2013-19 / 2020-26. Baseline = same-length windows at random other times (all days mean x 4).
Pass = excess >= +0.3%/event with quarter-clustered t >= 2 on the UNSEEN names in all three periods."""
import numpy as np, pandas as pd
rows = []
for tag, ev_file in [('live107', 'pead_events.csv'), ('unseen', 'pead_events_wide.csv')]:
    ev = pd.read_csv(ev_file, parse_dates=['day']); d = pd.read_pickle(f'/tmp/w/stk_{tag}.pkl')['Close']
    if tag == 'unseen': ev = ev[~ev.sym.isin(pd.read_csv('pead_events.csv').sym.unique())]
    spy = d['QQQ'] if 'SPY' not in d.columns else d['SPY']
    idx = d.index; out = []
    for _, e in ev.iterrows():
        if e.sym not in d.columns: continue
        i = idx.searchsorted(e.day)
        if i >= len(idx) or idx[i] != e.day or i < 7: continue
        a, b = idx[i - 6], idx[i - 2]
        p = d[e.sym]
        if not (np.isfinite(p[a]) and np.isfinite(p[b])): continue
        out.append(dict(day=e.day, x=(p[b] / p[a] - 1) - (spy[b] / spy[a] - 1) - 0.001))
    o = pd.DataFrame(out); o['q'] = o.day.dt.to_period('Q')
    # baseline: average 4-day excess of the universe over all days
    r4 = (d.drop(columns=[c for c in ['QQQ','SPY'] if c in d.columns]).pct_change(4).sub(spy.pct_change(4), axis=0)).stack()
    for per, lo, hi in [('2004-12','2004','2012-12-31'), ('2013-19','2013','2019-12-31'), ('2020-26','2020','2026-12-31')]:
        x = o[(o.day >= lo) & (o.day <= hi)]; qm = x.groupby('q').x.mean()
        base = r4.loc[lo:hi].mean()
        rows.append(dict(universe=tag, period=per, events=len(x), mean_pct=round(x.x.mean()*100, 2), base_pct=round(base*100, 2),
                         q_t=round(qm.mean()/qm.std()*np.sqrt(len(qm)), 2), hit=round((x.x > 0).mean()*100)))
print("benchmark: SPY if in the price file, else QQQ (files were downloaded with QQQ only)\n")
print(pd.DataFrame(rows).to_markdown(index=False))
