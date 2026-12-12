"""MRD by trend regime (12 Dec 2026, worker). Now (Dec 2026) QQQ/SMH/XLK are below SMA200 -> only the IBS path can buy.
How did MRD trades do below vs above SMA200? Per-trade-day returns of the live rule, 0.03%/side, per period.
Rule set in advance: drop the below-SMA200 IBS entries only if they lose money (mean < 0) in BOTH periods."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2
px = yf.download(['QQQ','SMH','XLK'], start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; COST = 0.0003
rows = []; daily = {}
for s in ['QQQ','SMH','XLK']:
    c = C[s].dropna(); h, l = H[s].reindex(c.index), L[s].reindex(c.index)
    ibs = (c - l) / (h - l).replace(0, np.nan); sma = c.rolling(200).mean(); up = c > sma
    on = (ibs < .3) | ((rsi2(c) < 20) & up)
    nxt = c.pct_change().shift(-1)
    new = on & ~on.shift(1, fill_value=False)
    r = nxt - COST * (new.astype(float) + (~on.shift(-1, fill_value=False)).astype(float))  # entry cost on new, exit cost when off next day
    daily[s] = (r.where(on, 0.0), up)
    for per, a, b in [('2005-15','2005','2015'), ('2016-26','2016','2026')]:
        for reg, mask in [('above SMA200', up), ('below SMA200', ~up)]:
            x = r[on & mask].loc[a:b].dropna()
            rows.append(dict(sym=s, period=per, regime=reg, days=len(x), mean_bp=round(x.mean()*1e4, 1),
                             t=round(x.mean()/x.std()*np.sqrt(len(x)), 2), hit=round((x > 0).mean()*100)))
df = pd.DataFrame(rows); print(df.to_markdown(index=False))
g = df.groupby(['period','regime']).apply(lambda z: pd.Series(dict(days=z.days.sum(), mean_bp=round((z.mean_bp*z.days).sum()/z.days.sum(),1)))).reset_index()
print('\npooled 3 ETFs:'); print(g.to_markdown(index=False))
# portfolio Sharpe: live vs drop-below-SMA entries
def sh(x): x = x.dropna(); return round(x.mean()/x.std()*np.sqrt(252), 2)
live = pd.concat([daily[s][0] for s in daily], axis=1).mean(axis=1)
only_up = pd.concat([daily[s][0].where(daily[s][1], 0.0) for s in daily], axis=1).mean(axis=1)
for per, a, b in [('2005-15','2005','2015'), ('2016-26','2016','2026')]:
    print(f"{per}: live Sharpe {sh(live.loc[a:b])}, only above-SMA200 entries {sh(only_up.loc[a:b])}")
