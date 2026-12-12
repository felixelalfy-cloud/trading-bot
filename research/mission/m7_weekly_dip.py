"""IBKR-friendly dip rule (12 Dec 2026, worker): fewer trades so a ~1,000 EUR account can pay the fees.
Weekly bars (Friday close). Buy QQQ (100% of account, one ETF -> one ticket) at the Friday close when weekly IBS < 0.3 or weekly RSI2 < 20;
hold 1 week (keep if signal again). Also daily-signal variant with 5-day hold. Cost per side: 1k EUR = 1.35 EUR + 0.03% spread ~= 0.17%;
3k ~= 0.08%; 0.03% (Alpaca) for reference. Periods 2005-15 / 2016-26. Pass = Sharpe >= 0.8 and t >= 2 in 2005-15 at 0.17%
AND beats QQQ buy & hold Sharpe in both periods."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download('QQQ', start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
c, h, l = (px[k].squeeze() for k in ('Close','High','Low')); r = c.pct_change()
wk = pd.DataFrame({'c': c.resample('W-FRI').last(), 'h': h.resample('W-FRI').max(), 'l': l.resample('W-FRI').min()}).dropna()
wibs = (wk.c - wk.l) / (wk.h - wk.l); wr = rsi2(wk.c)
rows = []
for nm, sig in [('weekly IBS<0.3 or RSI2<20', (wibs < .3) | (wr < 20)), ('weekly IBS<0.2', wibs < .2), ('weekly RSI2<10', wr < 10)]:
    # daily position: on from the Friday close for the next week
    pos = sig.astype(float).reindex(c.index, method='ffill').shift(1).fillna(0)
    pos[c.index < wk.index[0]] = 0
    for cost in (0.0017, 0.0008, 0.0003):
        x = pos * r - pos.diff().abs().fillna(0) * cost
        for per, a, b in [('2005-15','2005','2015'), ('2016-26','2016','2026')]:
            n_tr = pos.loc[a:b].diff().abs().sum() / 2 / ((int(b) - int(a) + 1))
            rows.append(dict(rule=nm, cost=f'{cost*100:.2f}%', period=per, **stats(x.loc[a:b]), expo=round(pos.loc[a:b].mean()*100), trips_yr=round(n_tr, 1)))
for per, a, b in [('2005-15','2005','2015'), ('2016-26','2016','2026')]:
    rows.append(dict(rule='QQQ buy & hold', cost='-', period=per, **stats(r.loc[a:b]), expo=100, trips_yr=0))
print(pd.DataFrame(rows).to_markdown(index=False))
