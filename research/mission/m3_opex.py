"""Options-expiration week (12 Dec 2026, worker). Rule fixed in advance: hold SPY / QQQ from the close of the Friday before
monthly opex week to the close of opex Friday (third Friday of the month; Thursday if Friday is a holiday). Compare per-day returns in vs out.
Periods 1994-2004 (SPY only), 2005-15, 2016-26. Pass = in-week mean > out-week mean with t >= 2 in all periods."""
import numpy as np, pandas as pd, yfinance as yf
px = yf.download(['SPY','QQQ'], start='1993-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
idx = px['SPY'].dropna().index
inw = pd.Series(False, idx)
for (y, m), g in pd.Series(idx, index=idx).groupby([idx.year, idx.month]):
    fr = pd.date_range(f'{y}-{m:02d}-01', periods=31, freq='D'); fr = fr[(fr.month == m) & (fr.weekday == 4)]
    third = fr[2]; days = idx[(idx > third - pd.Timedelta(days=7)) & (idx <= third)]
    inw[days] = True          # returns earned Mon..Fri of opex week (from previous Friday close)
rows = []
for s in ['SPY','QQQ']:
    r = px[s].pct_change()
    for per, a, b in [('1994-2004','1994','2004'), ('2005-15','2005','2015'), ('2016-26','2016','2026')]:
        x = r.loc[a:b].dropna(); m = inw.reindex(x.index).fillna(False)
        if len(x) < 500: continue
        i, o = x[m], x[~m]; se = np.sqrt(i.var()/len(i) + o.var()/len(o))
        rows.append(dict(sym=s, period=per, in_days=len(i), in_bp=round(i.mean()*1e4, 1), out_bp=round(o.mean()*1e4, 1),
                         diff_t=round((i.mean()-o.mean())/se, 2), in_sharpe=round(i.mean()/i.std()*np.sqrt(252), 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
