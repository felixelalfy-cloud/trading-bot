"""12 Dec 2026 (worker, M7): tme (Treasury month-end) on CME Micro 30-Year Yield futures: SHORT 1 yield future (= long bonds)
from the close of the 4th-last trading day to the close of the last trading day of the month. FRED DGS30, 2006-26 (and 1987-2001
unseen). Cost ~3.7 USD per round trip, 10 USD per bp. Then auct + tme together (1 contract each, never overlapping in practice)."""
import pandas as pd, numpy as np
Y = pd.read_csv('fred_DGS30.csv', index_col=0, parse_dates=True).iloc[:, 0].apply(pd.to_numeric, errors='coerce').dropna()
idx = Y.index; ym = idx.to_period('M')
last = pd.Series(idx, index=idx).groupby(ym).max()
rows = []
for p, d in last.items():
    i = idx.get_loc(d)
    if i < 4: continue
    rows.append(dict(month=d, dy_bp=(Y.iloc[i] - Y.iloc[i - 3]) * 100))
M = pd.DataFrame(rows).set_index('month'); M['pnl'] = -M.dy_bp * 10 - 3.7
A = pd.read_csv('m7_auct_micro_yield.md'.replace('.md', '.py')) if False else None
out = []
for per, a, b in [('1987-94', '1987', '1994'), ('1995-01', '1995', '2001'), ('2006-12', '2006', '2012'), ('2013-19', '2013', '2019'), ('2020-26', '2020', '2026')]:
    x = M.loc[a:b]; yrs = x.groupby(x.index.year).pnl.sum()
    out.append(dict(period=per, months=len(x), mean_dy_bp=round(x.dy_bp.mean(), 2), t=round(x.dy_bp.mean() / x.dy_bp.std() * np.sqrt(len(x)), 2),
                    pnl_month_usd=round(x.pnl.mean(), 1), worst_month_usd=round(x.pnl.min()), pnl_year_usd=round(yrs.mean()), worst_year_usd=round(yrs.min()),
                    years_up=f"{(yrs > 0).sum()}/{len(yrs)}"))
D = pd.DataFrame(out); print(D.to_string())
# combined with auct (same file logic)
Ap = pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date); rw = []
for a in Ap[Ap >= '2006-02-01']:
    i = idx.searchsorted(a)
    if i < len(idx) and idx[i] == a and i >= 5: rw.append(dict(d=a, pnl=(Y.iloc[i] - Y.iloc[i - 5]) * 1000 - 3.7))
W = pd.DataFrame(rw).set_index('d')
both = pd.concat([W.pnl, M.loc['2006-02':].pnl]).groupby(lambda d: d.year).sum()
s = f"\n\nauct + tme, 1 contract each, per year 2006-26: mean {both.mean():+.0f} USD, sd {both.std():.0f}, worst {both.min():+.0f}, years up {(both > 0).sum()}/{len(both)}, yearly Sharpe {both.mean() / both.std():.2f}\n\n" + both.round(0).to_frame('usd').T.to_markdown() + "\n"
print(s)
open('m7_tme_micro_yield.md', 'w').write('# M7: tme via Micro 30Y yield futures (12 Dec 2026)\n\nShort the yield future over the last 3 trading days of each month.\n\n' + D.to_markdown(index=False) + s)
