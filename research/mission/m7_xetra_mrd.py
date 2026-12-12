"""M7 (12 Dec 2026, worker): MRD on the EUR Nasdaq-100 ETFs Felix could buy at IBKR (Xetra bars, close 17:30 CET = mid US session).
EXXT.DE / EQQQ.DE (2008+), SXRV.DE (2010+). Same live rule on Xetra OHLC. Costs/side: 0.03% (ideal), 0.09% (~10k EUR account),
0.16% (~3k EUR), 0.43% (1k EUR, one third per order). Compare buy & hold in EUR. Periods 2009-15 / 2016-26."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
rows = []
for t in ['EXXT.DE', 'EQQQ.DE', 'SXRV.DE']:
    d = yf.download(t, start='2008-01-01', end='2026-12-12', auto_adjust=True, progress=False)
    c, h, l = (d[k].squeeze() for k in ('Close', 'High', 'Low'))
    ok = (h > l) & (d['Volume'].squeeze() > 0)
    ibs = ((c - l) / (h - l)).where(ok)
    on = ((ibs < .3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float)
    r = c.pct_change()
    for cost in (0.0003, 0.0009, 0.0016, 0.0043):
        x = on.shift(1) * r - on.diff().abs().shift(1).fillna(0) * cost
        for per, a, b in [('2009-15','2009','2015'), ('2016-26','2016','2026')]:
            if len(x.loc[a:b].dropna()) < 300: continue
            rows.append(dict(etf=t, cost=f'{cost*100:.2f}%', period=per, **stats(x.loc[a:b]), expo=round(on.loc[a:b].mean()*100)))
    for per, a, b in [('2009-15','2009','2015'), ('2016-26','2016','2026')]:
        if len(r.loc[a:b].dropna()) > 300: rows.append(dict(etf=t, cost='buy&hold', period=per, **stats(r.loc[a:b]), expo=100))
print(pd.DataFrame(rows).to_markdown(index=False))
