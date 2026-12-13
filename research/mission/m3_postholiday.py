"""Day after a market holiday (weekday closure; 3-day weekends and mid-week holidays) - 13 Dec 2026, worker.
SPY/QQQ/IWM/TLT/GLD close-to-close return on the first trading day after a non-weekend closure vs all other days.
Halves 1995-2010 / 2011-26. Pass = same sign, |t| >= 2 in both halves."""
import numpy as np, pandas as pd, yfinance as yf
px = yf.download(['SPY','QQQ','IWM','TLT','GLD'], start='1994-01-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
spy = px['SPY'].dropna(); idx = spy.index
bdays = pd.bdate_range(idx[0], idx[-1]); missing = set(bdays) - set(idx)
post = pd.Series([any((d - pd.Timedelta(days=k)) in missing for k in range(1, 4) if (d - pd.Timedelta(days=k)) > idx[0]) and
                  (idx.get_loc(d) > 0 and (d - idx[idx.get_loc(d) - 1]).days > (3 if d.weekday() == 0 else 1)) for d in idx], index=idx)
r = px.pct_change(); rows = []
for s in px.columns:
    for per, a, b in [('1995-2010', '1995', '2010'), ('2011-26', '2011', '2026')]:
        x = r[s].loc[a:b].dropna(); p = post.reindex(x.index).fillna(False)
        a1, b1 = x[p], x[~p]
        if len(a1) < 10: continue
        t = (a1.mean() - b1.mean()) / np.sqrt(a1.var() / len(a1) + b1.var() / len(b1))
        rows.append(dict(sym=s, period=per, n=len(a1), post_bp=round(a1.mean() * 1e4, 1), other_bp=round(b1.mean() * 1e4, 1), t=round(t, 2), hit=round((a1 > 0).mean(), 2)))
o = pd.DataFrame(rows).to_markdown(index=False); print(o); print('post-holiday days:', int(post.sum()))
open('m3_postholiday.md', 'w').write('# Day after a market holiday (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
