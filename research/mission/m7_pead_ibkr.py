"""12 Dec 2026 pm (worker, M7): PEAD for the ~1,000 EUR IBKR account? Single US stocks have no KID problem; IBKR US stock
commission ~USD 1 min per order (fixed) -> ~0.2%/side on ~500 USD positions (+ spread; hold USD to avoid FX each time).
Strong events only (gap >= 10% or surprise >= 10%), both universes (346 names), max K open, w = 1/K, hold 40d.
Entry (a) at the reaction-day close (Felix at 21:50 Berlin), (b) at the next day's open (order placed the evening before).
Cost 0.25%/side. Per period: CAGR, Sharpe, DD, alpha vs SPY. Pass = Sharpe >= 0.8 in all periods and t >= 2 overall."""
import numpy as np, pandas as pd
from lib import stats, alpha
px = pd.read_pickle('/tmp/claude-0/pead_oc.pkl'); C = px['Close']; O = px['Open']; idx = C.index; R = C.pct_change()
col = {c: i for i, c in enumerate(C.columns)}; Cv = C.values; Ov = O.values
E = pd.concat([pd.read_csv(f, parse_dates=['day']) for f in ['pead_events.csv', 'pead_events_wide.csv']])
E = E[(E.gap >= 5) & E.held & (E.surprise > 0) & ((E.gap >= 10) | (E.surprise >= 10)) & E.sym.isin(col)].copy()
E['i'] = idx.searchsorted(E.day.values); E = E[E.i < len(idx) - 1].sort_values(['i', 'gap'], ascending=[True, False])
byday = {i: g.sym.tolist() for i, g in E.groupby('i')}
def sim(K, entry, cost=0.0025, hold=40):
    w = 1.0 / K; out = np.zeros(len(idx)); open_ = []   # (s, i_entry, entry_price, last_px)
    pend = []
    for i in range(len(idx)):
        r = 0.0; keep = []
        for p in open_:
            s, i0, last = p; c = Cv[i, s]
            if np.isfinite(c) and np.isfinite(last): r += w * (c / last - 1)
            if i - i0 >= hold: r -= w * cost
            else: keep.append((s, i0, c if np.isfinite(c) else last))
        open_ = keep
        if entry == 'open':
            for s in pend:
                if len(open_) < K and not any(p[0] == s for p in open_) and np.isfinite(Ov[i, s]):
                    r += w * (Cv[i, s] / Ov[i, s] - 1) - w * cost; open_.append((s, i, Cv[i, s]))
            pend = []
        for sym in byday.get(i, []):
            s = col[sym]
            if entry == 'close':
                if len(open_) < K and not any(p[0] == s for p in open_): open_.append((s, i, Cv[i, s])); r -= w * cost
            else: pend.append(s)
        out[i] = r
    return pd.Series(out, index=idx)
rows = []
for K in (2, 3):
    for entry in ('close', 'open'):
        r = sim(K, entry)
        for per, a, b in [('2004-12', '2004', '2012'), ('2013-19', '2013', '2019'), ('2020-26', '2020', '2026'), ('all', '2004', '2026')]:
            x = r.loc[a:b]; rows.append(dict(K=K, entry=entry, period=per, **stats(x), **alpha(x, R['SPY'].loc[a:b])))
spy = R['SPY']
for per, a, b in [('2004-12', '2004', '2012'), ('2013-19', '2013', '2019'), ('2020-26', '2020', '2026'), ('all', '2004', '2026')]:
    rows.append(dict(K='SPY', entry='hold', period=per, **stats(spy.loc[a:b])))
D = pd.DataFrame(rows)
md = ["# PEAD strong-only for the small IBKR account (12 Dec 2026 pm, worker)", "", "0.25%/side, w = 1/K, 346 names, 40-day hold.", "", D.to_markdown(index=False)]
open('m7_pead_ibkr.md', 'w').write("\n".join(md)); print("\n".join(md))
