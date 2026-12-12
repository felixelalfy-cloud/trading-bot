"""Robustness of 12-1 momentum top N (monthly) found in m3_52wh.md. Survivorship check: universe = only the 107 PEAD names
(picked to include later losers: INTC, BA, WBA, F, GE, C, AIG ...) vs the 246 others. Grid N 5/10/20, lookback 6-1 / 12-1.
Per-year excess vs EW. Also with SPY>SMA200 filter (cash otherwise)."""
import json, numpy as np, pandas as pd
from lib import stats, alpha
C = pd.read_pickle('/tmp/claude-0/rev_px.pkl'); R = C.pct_change(); idx = C.index
me = [idx[idx <= d][-1] for d in C.resample('ME').last().index]
U107 = [s for s in json.load(open('../brute/live_tomorrow.json'))['strategies'][2]['symbols'] if s in C.columns]
OTH = [s for s in C.columns if s not in U107 + ['SPY', 'QQQ']]
spy_ok = C['SPY'] > C['SPY'].rolling(200).mean()
def run(stk, lb=252, n=10, trend=False, cost=0.0003):
    sc = C[stk].shift(21) / C[stk].shift(lb) - 1
    W = pd.DataFrame(0.0, index=me, columns=stk)
    for d in me:
        if trend and not spy_ok.loc[d]: continue
        s = sc.loc[d].dropna()
        if len(s) < 40: continue
        W.loc[d, s.nlargest(n).index] = 1.0 / n
    Wd = W.reindex(idx).ffill().shift(1).fillna(0)
    return (Wd * R[stk].fillna(0)).sum(axis=1) - Wd.diff().abs().sum(axis=1).fillna(0) * cost
rows = []
for uname, stk in [('107 live names', U107), ('246 others', OTH)]:
    ew = R[stk].mean(axis=1)
    for lb in (147, 252):
        for n in (5, 10, 20):
            for tr in (False, True):
                r = run(stk, lb, n, tr)
                for per, a, b in [('2005-15', '2005', '2015'), ('2016-26', '2016', '2026')]:
                    x = r.loc[a:b]; ex = (r - ew).loc[a:b]; s = stats(x)
                    rows.append(dict(universe=uname, lb=f"{lb//21 - 1 if lb==147 else 11}-1m" if False else ('6-1' if lb == 147 else '12-1'), n=n, trend=tr, period=per,
                                     sharpe=s['sharpe'], cagr=s['cagr'], maxdd=s['maxdd'], ex_yr=round(ex.mean()*252*100, 1), ex_t=stats(ex)['t']))
D = pd.DataFrame(rows)
piv = D.pivot_table(index=['universe', 'lb', 'n', 'trend'], columns='period', values=['sharpe', 'ex_t', 'maxdd'])
r = run(U107); ew = R[U107].mean(axis=1); ex = (r - ew).loc['2005':]
yr = ex.groupby(ex.index.year).sum().mul(100).round(1)
md = ["# 12-1 momentum robustness (monthly, top N, 0.03%/side)\n", piv.round(2).to_markdown(),
      "\n\n## Excess vs EW per year, 107 names, 12-1, top10 (sum of daily, %)\n", yr.to_frame('ex').T.to_markdown()]
open('m3_mom_robust.md', 'w').write("\n".join(md)); print("\n".join(md))
