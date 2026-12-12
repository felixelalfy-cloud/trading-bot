"""Sector ETF momentum MONTHLY (9 SPDR sectors; weekly version failed in batch1). Copied from country test: (12 Dec 2026, worker). Universe fixed in advance: 16 iShares country ETFs (EWJ EWG EWU EWC EWA EWZ EWH EWS EWT EWY
EWW EWL EWP EWQ EWI EWN). Month-end: hold the top 3 by 12-1 month return (also 6m), equal weight, only if their return > 0 (else cash).
Cost 0.05%/side. Benchmark: equal-weight all 16 monthly. Pass = Sharpe >= 0.8 and excess t >= 2 in both 2005-15 / 2016-26."""
import numpy as np, pandas as pd, yfinance as yf
from lib import stats
U = ['XLB','XLE','XLF','XLI','XLK','XLP','XLU','XLV','XLY']
px = yf.download(U, start='1998-12-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
R = px.pct_change(); idx = px.index; COST = 0.0005
last = pd.Series(idx, index=idx).groupby(idx.to_period('M')).transform('max') == idx
def strat(lb, skip):
    mom = px.shift(skip) / px.shift(lb) - 1; tgt = pd.DataFrame(np.nan, index=idx, columns=U)
    for d in idx[last]:
        m = mom.loc[d].dropna(); top = m.sort_values().index[-3:]; row = pd.Series(0.0, index=U)
        row[[t for t in top if m[t] > 0]] = 1 / 3; tgt.loc[d] = row
    W = tgt.ffill().fillna(0).shift(1).fillna(0)
    return (W * R).sum(axis=1) - W.diff().abs().sum(axis=1).fillna(0) * COST
ew = R.mean(axis=1)
rows = []
for nm, x in [('top3 12-1m', strat(252, 21)), ('top3 6m', strat(126, 0)), ('top3 3m', strat(63, 0)), ('EW all 9', ew)]:
    for per, a, b in [('2000-04','2000','2004'), ('2005-15','2005','2015'), ('2016-26','2016','2026')]:
        ex = (x - ew).loc[a:b]
        rows.append(dict(rule=nm, period=per, **stats(x.loc[a:b]), excess_yr=round(ex.mean()*252*100, 1), excess_t=round(ex.mean()/ex.std()*np.sqrt(len(ex)), 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
