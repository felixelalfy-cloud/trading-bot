"""Older unseen period (12 Dec 2026, worker): MRD live rule on SPY (1993+) and DIA (1998+) in 1994-2004, never tested.
Checks whether the dip effect existed before the 2005-26 sample. 0.03% and 0.06%/side. Compare SPY buy & hold."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['SPY','DIA'], start='1993-01-01', end='2005-01-01', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']
rows = []
for s in ['SPY','DIA']:
    c = C[s].dropna(); h, l = H[s].reindex(c.index), L[s].reindex(c.index)
    ibs = (c - l) / (h - l).replace(0, np.nan)
    on = ((ibs < .3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float)
    for cost in (0.0003, 0.0006):
        x = on.shift(1) * c.pct_change() - on.diff().abs().shift(1).fillna(0) * cost
        for per, a, b in [('1994-99','1994','1999'), ('2000-04','2000','2004')]:
            rows.append(dict(sym=s, cost=f'{cost*100:.2f}%', period=per, **stats(x.loc[a:b])))
    for per, a, b in [('1994-99','1994','1999'), ('2000-04','2000','2004')]:
        rows.append(dict(sym=s, cost='buy&hold', period=per, **stats(c.pct_change().loc[a:b])))
print(pd.DataFrame(rows).to_markdown(index=False))
