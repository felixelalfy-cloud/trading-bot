"""12 Dec 2026 (worker) new path: 52-week-high momentum (George & Hwang), monthly, fixed in advance.
At each month-end: rank stocks by close / max(close, 252d); hold the top N equal weight for a month.
Compare with the equal-weight universe (controls part of the survivorship bias: the universe is today's names)
and with 12-1 month momentum top N. Cost 0.03%/side on turnover. Universe 346 current US large/mid caps (cached prices)."""
import numpy as np, pandas as pd
from lib import stats, alpha
C = pd.read_pickle('/tmp/claude-0/rev_px.pkl'); R = C.pct_change()
stk = [s for s in C.columns if s not in ('SPY', 'QQQ')]
idx = C.index; me = [idx[idx <= d][-1] for d in C.resample('ME').last().index]
hi = C[stk] / C[stk].rolling(252, min_periods=240).max()
mom = C[stk].shift(21) / C[stk].shift(252) - 1
def run(score, n=10, cost=0.0003):
    W = pd.DataFrame(0.0, index=me, columns=stk)
    for d in me:
        s = score.loc[d].dropna()
        if len(s) < 100: continue
        W.loc[d, s.nlargest(n).index] = 1.0 / n
    Wd = W.reindex(idx).ffill().shift(1).fillna(0)
    return (Wd * R[stk].fillna(0)).sum(axis=1) - Wd.diff().abs().sum(axis=1).fillna(0) * cost
ew = R[stk].loc[:, :].mean(axis=1)
rows = []
for nm, r in [('52wH top10', run(hi)), ('52wH top30', run(hi, 30)), ('12-1 mom top10', run(mom)), ('12-1 mom top30', run(mom, 30)),
              ('EW universe', ew), ('QQQ', R['QQQ']), ('SPY', R['SPY'])]:
    for per, a, b in [('2005-15', '2005', '2015'), ('2016-26', '2016', '2026')]:
        x = r.loc[a:b]; ex = (r - ew).loc[a:b]
        rows.append(dict(name=nm, period=per, **stats(x), excess_vs_EW_t=stats(ex)['t'], excess_vs_EW_yr=round(ex.mean() * 252 * 100, 1),
                         **alpha(x, R['SPY'].loc[a:b])))
md = ["# 52-week-high and 12-1 momentum, monthly, top N (346 current names; survivorship bias -> judge the excess vs EW universe)\n",
      pd.DataFrame(rows).to_markdown(index=False)]
open('m3_52wh.md', 'w').write("\n".join(md)); print("\n".join(md))
