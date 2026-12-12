"""Gold into COMEX first notice day (12 Dec 2026, worker). Active gold months: Feb, Apr, Jun, Aug, Oct, Dec; first notice day
~ last business day of the month BEFORE (Jan, Mar, May, Jul, Sep, Nov). Lore: longs liquidate/roll in the days before FND ->
gold weak. Window: trading days -5..-1 before the last trading day of those months (return days), vs the same window in the
other months (control for generic month-end) and vs all other days. GLD 2005-15 / 2016-26. Pass = t <= -2 both vs control."""
import numpy as np, pandas as pd, yfinance as yf
g = yf.download('GLD', start='2004-12-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].squeeze()
r = g.pct_change().dropna(); idx = r.index; ym = idx.to_period('M')
rank_back = pd.Series(1, index=idx).groupby(ym).cumcount(ascending=False)      # 0 = last day
win = (rank_back >= 1) & (rank_back <= 5)
fnd_m = idx.month.isin([1, 3, 5, 7, 9, 11])
rows = []
for per, a, b in [('2005-15', '2005', '2015'), ('2016-26', '2016', '2026')]:
    x = r.loc[a:b]; w = win.loc[a:b]; f = pd.Series(fnd_m, index=idx).loc[a:b]
    i, c, o = x[w & f], x[w & ~f], x[~w]
    t1 = (i.mean() - c.mean()) / np.sqrt(i.var() / len(i) + c.var() / len(c)); t2 = (i.mean() - o.mean()) / np.sqrt(i.var() / len(i) + o.var() / len(o))
    rows.append(dict(per=per, fnd_window_bp=round(i.mean() * 1e4, 1), same_window_other_months_bp=round(c.mean() * 1e4, 1), other_days_bp=round(o.mean() * 1e4, 1),
                     t_vs_control=round(t1, 2), t_vs_other_days=round(t2, 2), n=len(i)))
print(pd.DataFrame(rows).to_markdown(index=False))
