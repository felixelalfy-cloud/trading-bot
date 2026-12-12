"""12 Dec 2026 pm (worker): PEAD exit rules vs the live fixed 40-day hold. Paper sleeve as now: strong 10% / weak 5% on the
107 names + strong-only 10% on the 239 others (peadw), shared max 5 open, 0.05%/side, idle cash 0%.
Exits fixed in advance: (L) live 40d, (A) stop when a close is below the reaction-day OPEN (gap filled),
(B) stop when a close is below the pre-earnings close, (C) 40d but exit early once +15% (take profit).
Keep a change only if sleeve Sharpe AND return improve in all 3 periods (2004-12 / 2013-19 / 2020-26).
Prices: yfinance adjusted (/tmp/claude-0/pead_oc.pkl, saved by the download step)."""
import numpy as np, pandas as pd
from lib import stats, alpha
px = pd.read_pickle('/tmp/claude-0/pead_oc.pkl'); C = px['Close']; O = px['Open']; idx = C.index; R = C.pct_change()
col = {c: i for i, c in enumerate(C.columns)}; Cv = C.values; Ov = O.values; Rv = R.values
def ev(f, wide):
    E = pd.read_csv(f, parse_dates=['day']); E = E[(E.gap >= 5) & E.held & (E.surprise > 0)].copy()
    E['strong'] = (E.gap >= 10) | (E.surprise >= 10)
    E['w'] = np.where(E.strong, 0.10, 0.0 if wide else 0.05); E['rank'] = int(wide)
    return E[E.w > 0]
E = pd.concat([ev('pead_events.csv', False), ev('pead_events_wide.csv', True)])
E = E[E.sym.isin(col)]
E['i'] = idx.searchsorted(E.day.values); E = E[E.i < len(idx)].sort_values(['i', 'rank', 'sym'])
byday = {i: g for i, g in E.groupby('i')}
def sim(mode, hold=40, K=5, cost=0.0005):
    out = np.zeros(len(idx)); open_ = []
    for i in range(len(idx)):
        r = 0.0; keep = []
        for p in open_:
            s, i0, w, ref_o, ref_pc = p; x = Rv[i, s]; x = x if np.isfinite(x) else 0.0; r += w * x
            c = Cv[i, s]; done = i - i0 >= hold
            if mode == 'A' and c < ref_o: done = True
            if mode == 'B' and c < ref_pc: done = True
            if mode == 'C' and c >= Cv[i0, s] * 1.15: done = True
            if done: r -= w * cost
            else: keep.append(p)
        open_ = keep
        if i in byday:
            for _, e in byday[i].iterrows():
                s = col[e.sym]
                if len(open_) < K and not any(p[0] == s for p in open_):
                    open_.append((s, i, e.w, Ov[i, s], Cv[i - 1, s])); r -= e.w * cost
        out[i] = r
    return pd.Series(out, index=idx)
rows = []
for m in ['L', 'A', 'B', 'C']:
    r = sim(m)
    for per, a, b in [('2004-12', '2004', '2012'), ('2013-19', '2013', '2019'), ('2020-26', '2020', '2026')]:
        x = r.loc[a:b]; rows.append(dict(exit=m, period=per, **stats(x), **alpha(x, R['SPY'].loc[a:b])))
D = pd.DataFrame(rows)
md = ["# PEAD exit rules vs live 40-day hold (12 Dec 2026 pm, worker)", "",
      "L live 40d; A stop below reaction-day open; B stop below pre-earnings close; C take profit +15%. Sleeve on the whole account.", "",
      D.to_markdown(index=False)]
open('pead_stop.md', 'w').write("\n".join(md)); print("\n".join(md))
