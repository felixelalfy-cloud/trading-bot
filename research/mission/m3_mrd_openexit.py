"""MRD: where does the edge come from - overnight (close->next open) or next day (open->close)? (12 Dec 2026, worker)
Live: buy at close, sell at next close (keep if re-signal). Variant O: sell at next OPEN (no re-signal hold possible, so 1 round trip per signal day).
Split of the live trade-day return into overnight and intraday parts. 0.03%/side. Switch only if +0.05 Sharpe in BOTH periods."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK'], start='2003-01-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L, O = px['Close'], px['High'], px['Low'], px['Open']; COST = 0.0003
legs = {'live': [], 'O': [], 'on_part': [], 'id_part': []}
for s in ['QQQ','SMH','XLK']:
    c = C[s].dropna(); h, l, o = H[s].reindex(c.index), L[s].reindex(c.index), O[s].reindex(c.index)
    ibs = (c - l) / (h - l).replace(0, np.nan)
    on = ((ibs < .3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float)
    p = on.shift(1).fillna(0)
    ovn = o / c.shift(1) - 1; intr = c / o - 1
    legs['live'].append(p * c.pct_change() - on.diff().abs().shift(1).fillna(0) * COST)
    legs['O'].append(p * ovn - p * 2 * COST)
    legs['on_part'].append(p * ovn); legs['id_part'].append(p * ((1 + c.pct_change()) / (1 + ovn) - 1))
rows = []
for k, v in legs.items():
    x = pd.concat(v, axis=1).mean(axis=1)
    for per, a, b in [('2005-15','2005','2015'), ('2016-26','2016','2026')]:
        y = x.loc[a:b]; days = (y != 0).sum()
        rows.append(dict(variant={'live':'live (close->close)','O':'exit at next open','on_part':'overnight part, gross','id_part':'next-day intraday part, gross'}[k],
                         period=per, **stats(y), sum_pct_yr=round(y.sum() / (int(b) - int(a) + 1) * 100, 1)))
print(pd.DataFrame(rows).to_markdown(index=False))
