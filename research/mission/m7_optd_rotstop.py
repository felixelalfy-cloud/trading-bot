"""17 Dec 2026 (worker, run N): option D rotation leg with a mid-month trend stop (after the 2026 gold crash, m7_optd_2026.md).
Base = frozen option D (tools/optd_shadow.run: month-end, 50% vol-scaled QQQ + 50% better of TLT/GLD by 126d mom if > 0, 10-pt band,
1.40 EUR per ticket on 1,000 EUR, 0.05% spread). Variant S: on any day the held rotation asset closes below its N-day SMA (N = 100 / 50,
fixed in advance), move that 50% to money market until the next month-end decision (one extra ticket). Pass = Sharpe up AND max DD
better in BOTH 2006-15 and 2016-26."""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(H)), 'tools'))
import optd_shadow as o
from lib import stats
px = o.download(['QQQ', 'TLT', 'GLD', 'SHY'], start='2004-11-18')
def run_stop(px, n, acct=1000.0, fee=1.40, spread=0.0005):
    r0, W0, q = o.run(px, start='2005-06-01')
    W = W0.copy()           # W0 is already shifted (weights used on each day)
    sma = px.rolling(n).mean(); below = (px < sma).shift(1).fillna(False)     # known at yesterday's close
    stopped = None; extra = pd.Series(0.0, index=W.index)
    month = W.index.to_period('M')
    for i, d in enumerate(W.index):
        if i and month[i] != month[i - 1]: stopped = None             # new month: the month-end decision applies again
        for a in ['TLT', 'GLD']:
            if W.at[d, a] > 0 and (stopped == a or below.at[d, a]):
                if stopped != a: extra.iloc[i] = 1; stopped = a
                W.at[d, 'SHY'] += W.at[d, a]; W.at[d, a] = 0.0
    R = px.pct_change().fillna(0).loc[W.index]
    r = (W * R[W.columns]).sum(axis=1) - W.diff().abs().sum(axis=1).fillna(0) * spread
    base_tk = (W0.diff().abs().sum(axis=1) > 0).astype(float)
    r = r - (base_tk + extra) * fee / acct
    return r
r0, _, q = o.run(px, start='2005-06-01')
rows = []
for name, r in [('base (frozen)', r0), ('stop SMA100', run_stop(px, 100)), ('stop SMA50', run_stop(px, 50))]:
    for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026'), ('2026 YTD', '2026', '2026')]:
        s = stats(r.loc[a:b]) if per != '2026 YTD' else dict(cagr=round(((1 + r.loc[a:b]).prod() - 1) * 100, 1), sharpe=None, maxdd=round((((1 + r.loc[a:b]).cumprod()) / ((1 + r.loc[a:b]).cumprod()).cummax() - 1).min() * 100, 1))
        rows.append(dict(variant=name, period=per, cagr_or_ret=s['cagr'], sharpe=s['sharpe'], maxdd=s['maxdd']))
T = pd.DataFrame(rows); print(T.to_string())
open(os.path.join(H, 'm7_optd_rotstop.md'), 'w').write('# Option D rotation leg with a mid-month trend stop (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
