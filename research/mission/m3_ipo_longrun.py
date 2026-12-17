"""17 Dec 2026 (worker, run N): IPO long-run underperformance (Ritter 1991) on the Nasdaq IPO calendar data (m3_ipo_lockup.py universe).
Pre-registered: each month-end hold equal weight all IPOs aged 6-36 months (with prices), measure basket minus IWM (monthly).
A SHORT sleeve earns -(basket-IWM) minus borrow 3%/yr minus 0.10%/side turnover. Pass = short Sharpe >= 0.8 and t >= 2 in both
2011-18 and 2019-26. Bias: IPOs missing on Yahoo are mostly delisted failures -> the basket looks BETTER than reality (against a short)."""
import os, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__))
import importlib.util
src = open(os.path.join(H, 'm3_ipo_lockup.py')).read().split("idx = C.index")[0]
g = {'__file__': os.path.join(H, 'm3_ipo_lockup.py')}; exec(src, g)
U, C = g['U'], g['C']
from lib import stats
me = C.resample('ME').last(); R = me.pct_change()
ipo = U.set_index('sym').date
rows = []
for i in range(1, len(me)):
    t0, t1 = me.index[i - 1], me.index[i]
    age = (t0 - ipo).dt.days / 30.4
    names = [s for s in age[(age >= 6) & (age <= 36)].index if s in R.columns and not np.isnan(R.at[t1, s]) and not np.isnan(me.at[t0, s])]
    if len(names) < 10: continue
    rows.append(dict(d=t1, n=len(names), bask=R.loc[t1, names].clip(-0.9, 3).mean(), iwm=R.at[t1, 'IWM']))
M = pd.DataFrame(rows).set_index('d')
M['short'] = -(M.bask - M.iwm) - 0.03 / 12 - 0.002 * 0.1   # ~10% of names change per month
out = []
for per, a, b in [('2011-18', '2011', '2018'), ('2019-26', '2019', '2026'), ('all', '2011', '2026')]:
    x = M.loc[a:b]
    s = x.short; sh = s.mean() / s.std() * 12 ** .5; t = s.mean() / s.std() * len(s) ** .5
    out.append(dict(period=per, months=len(x), avg_names=int(x.n.mean()), basket_yr=round(x.bask.mean() * 1200, 1), iwm_yr=round(x.iwm.mean() * 1200, 1),
                    short_net_yr=round(s.mean() * 1200, 1), short_sharpe=round(sh, 2), short_t=round(t, 2), worst_month=round(s.min() * 100, 1)))
T = pd.DataFrame(out); print(T.to_string())
yr = M.short.groupby(M.index.year).sum().mul(100).round(1)
open(os.path.join(H, 'm3_ipo_longrun.md'), 'w').write('# IPO long-run underperformance short (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False)
    + '\n\nShort sleeve per year %: ' + ', '.join(f'{k}:{v}' for k, v in yr.items()) + '\n')
print(yr.to_dict())
