"""PEAD live rule as a portfolio sleeve: hold 20 vs 40 days, max 5 vs 10 slots, 10% each, 0.05%/side. Both universes.
Sleeve return on the whole account (cash idle 0%). Judge alpha vs SPY by period."""
import numpy as np, pandas as pd
from lib import stats, alpha
C = pd.read_pickle('/tmp/claude-0/rev_px.pkl'); R = C.pct_change(); idx = C.index
def events(f):
    E = pd.read_csv(f, parse_dates=['day']); return E[(E.gap >= 5) & E.held & (E.surprise > 0)].groupby('day')['sym'].apply(list).to_dict()
def sim(evd, hold, K, w=0.10, cost=0.0005):
    out = np.zeros(len(idx)); open_ = []
    Rv = R.values; col = {c: i for i, c in enumerate(R.columns)}
    for i, d in enumerate(idx):
        r = 0.0; keep = []
        for p in open_:
            x = Rv[i, col[p[0]]]; r += w * (x if np.isfinite(x) else 0.0)
            if i - p[1] >= hold: r -= w * cost
            else: keep.append(p)
        open_ = keep
        for s in evd.get(d, []):
            if len(open_) < K and s in col and not any(p[0] == s for p in open_): open_.append((s, i)); r -= w * cost
        out[i] = r
    return pd.Series(out, index=idx)
rows = []
for u, f in [('107 live', 'pead_events.csv'), ('246 others', 'pead_events_wide.csv')]:
    evd = events(f)
    for hold in (20, 40):
        for K in (5, 10):
            r = sim(evd, hold, K)
            for per, a, b in [('2004-12', '2004', '2012'), ('2013-19', '2013', '2019'), ('2020-26', '2020', '2026')]:
                x = r.loc[a:b]; rows.append(dict(universe=u, hold=hold, slots=K, period=per, **stats(x), **alpha(x, R['SPY'].loc[a:b])))
D = pd.DataFrame(rows)
piv = D.pivot_table(index=['universe', 'hold', 'slots'], columns='period', values=['sharpe', 'alpha_yr', 'alpha_t'])
md = ["# PEAD sleeve: hold 20 vs 40 days, 5 vs 10 slots (10% each), alpha vs SPY\n", piv.round(2).to_markdown(), "\n\n", D.to_markdown(index=False)]
open('pead_hold.md', 'w').write("\n".join(md)); print("\n".join(md[:2]))
