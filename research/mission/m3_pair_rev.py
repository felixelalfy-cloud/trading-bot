"""Relative dip (pair) reversal (12 Dec 2026, worker): market-neutral daily sleeve. Rule fixed in advance:
if today's return of A minus B <= -k (k = 1.0%), go long A / short B (equal $) at the close for 1 day (keep while signal on).
Pairs: QQQ/SPY, SMH/QQQ, XLK/SPY, IWM/SPY. Cost 0.03%/side each leg + 0.5%/yr borrow on the short. Pass = Sharpe >= 0.8, t >= 2 both periods."""
import numpy as np, pandas as pd, yfinance as yf
from lib import stats
px = yf.download(['QQQ','SPY','SMH','XLK','IWM'], start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
R = px.pct_change(); COST = 0.0003
rows = []; legs = []
for a, b in [('QQQ','SPY'), ('SMH','QQQ'), ('XLK','SPY'), ('IWM','SPY')]:
    for k in (0.01, 0.015):
        d = R[a] - R[b]; on = (d <= -k).astype(float)
        x = on.shift(1) * d - on.diff().abs().shift(1).fillna(0) * 2 * COST - on.shift(1) * 0.005 / 252
        if k == 0.01: legs.append(x)
        for per, p0, p1 in [('2005-15','2005','2015'), ('2016-26','2016','2026')]:
            rows.append(dict(pair=f'{a}/{b}', k=f'{k*100:.1f}%', period=per, **stats(x.loc[p0:p1]), days=int(on.loc[p0:p1].sum())))
allp = pd.concat(legs, axis=1).mean(axis=1)
for per, p0, p1 in [('2005-15','2005','2015'), ('2016-26','2016','2026')]:
    rows.append(dict(pair='all 4 (k 1%)', k='1.0%', period=per, **stats(allp.loc[p0:p1]), days=0))
print(pd.DataFrame(rows).to_markdown(index=False))
