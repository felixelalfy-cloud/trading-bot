"""Kill switch for MRD (12 Dec 2026, worker). After the dot-com finding (DD -36%): does pausing MRD help?
K1: trade MRD only when its own (shadow) equity curve is above its 100-day SMA. K2: pause while shadow DD from peak < -15%,
resume when shadow DD > -10%. Periods 2000-04, 2005-15, 2016-26. Adopt only if max DD improves >= 5 pts in 2000-04
and Sharpe drops <= 0.05 in both later periods."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK'], start='1998-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; COST = 0.0003
legs = []
for s in ['QQQ','SMH','XLK']:
    c = C[s].dropna(); h, l = H[s].reindex(c.index), L[s].reindex(c.index)
    ibs = (c - l) / (h - l).replace(0, np.nan)
    on = ((ibs < .3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float)
    legs.append(on.shift(1) * c.pct_change() - on.diff().abs().shift(1).fillna(0) * COST)
mrd = pd.concat(legs, axis=1).mean(axis=1, skipna=True).fillna(0)
eq = (1 + mrd).cumprod()
k1 = (eq > eq.rolling(100).mean()).astype(float).shift(1).fillna(1)
dd = eq / eq.cummax() - 1; st_ = []; on = True
for v in dd.values:
    if on and v < -0.15: on = False
    elif not on and v > -0.10: on = True
    st_.append(1.0 if on else 0.0)
k2 = pd.Series(st_, eq.index).shift(1).fillna(1)
rows = []
for nm, x in [('MRD live', mrd), ('K1 equity > SMA100', mrd * k1), ('K2 pause DD<-15%, resume >-10%', mrd * k2)]:
    for per, a, b in [('2000-04','2000','2004'), ('2005-15','2005','2015'), ('2016-26','2016','2026')]:
        rows.append(dict(rule=nm, period=per, **stats(x.loc[a:b])))
print(pd.DataFrame(rows).to_markdown(index=False))
print(f"\ntime paused: K1 {(1-k1.loc['2005':]).mean()*100:.0f}%, K2 {(1-k2.loc['2005':]).mean()*100:.0f}% (2005-26)")
