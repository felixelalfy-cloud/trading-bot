"""EIA weekly petroleum report day (Wednesday 10:30 ET; Thursday in holiday weeks - ignored) (12 Dec 2026, worker).
Announcement-premium idea for oil: is USO / XLE return on Wednesdays different from other days? And natural gas storage
(Thursday) for UNG. Rule fixed in advance. 2007-16 / 2017-26. Pass = same sign |t| >= 2 both and > 6 bp."""
import numpy as np, pandas as pd, yfinance as yf
px = yf.download(['USO', 'XLE', 'UNG'], start='2006-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
rows = []
for s, wd, lab in [('USO', 2, 'Wed (EIA oil)'), ('XLE', 2, 'Wed (EIA oil)'), ('UNG', 3, 'Thu (EIA gas)')]:
    r = px[s].pct_change()
    for per, a, b in [('2007-16', '2007', '2016'), ('2017-26', '2017', '2026')]:
        x = r.loc[a:b].dropna(); m = x.index.weekday == wd; i, o = x[m], x[~m]
        se = np.sqrt(i.var() / len(i) + o.var() / len(o))
        rows.append(dict(sym=s, day=lab, per=per, n=len(i), day_bp=round(i.mean() * 1e4, 1), other_bp=round(o.mean() * 1e4, 1), diff_t=round((i.mean() - o.mean()) / se, 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
# placebo: every weekday for UNG; and a short-UNG-on-Thursday sleeve (short at Wed close, cover Thu close), 0.03%/side + borrow ignored
r = px['UNG'].pct_change().dropna()
print('\nUNG by weekday (bp/day):'); print((r.groupby([np.where(r.index.year <= 2016, '2007-16', '2017-26'), r.index.weekday]).mean().unstack(0) * 1e4).round(1).to_markdown())
sl = -r[r.index.weekday == 3] - 0.0006
for per, a, b in [('2007-16', '2007', '2016'), ('2017-26', '2017', '2026')]:
    z = sl.loc[a:b]; print(per, f"short-UNG-Thursday: {z.mean()*1e4:.1f} bp/trade, t {z.mean()/z.std()*np.sqrt(len(z)):.2f}, ann. Sharpe on active days {z.mean()/z.std()*np.sqrt(52):.2f}, hit {(z>0).mean()*100:.0f}%")
