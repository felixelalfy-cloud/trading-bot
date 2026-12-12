"""Pre-FOMC drift (12 Dec 2026, worker; Lucca & Moench 2015 found it in 1994-2011). Dates: fomc_dates.csv (scheduled decisions,
from https://eco3min.fr/en/every-fomc-rate-decision-since-1990/ ; 2020-03 emergency moves excluded; Mar 2020 scheduled meeting was cancelled).
Rule fixed in advance: hold SPY (or QQQ) from the close the day BEFORE the decision to the close of decision day (~8 days/yr).
Compare the decision-day return vs all other days. Periods 2005-11 / 2012-19 / 2020-26. Pass = t >= 2 in at least the two later periods."""
import numpy as np, pandas as pd, yfinance as yf
f = pd.to_datetime(pd.read_csv('fomc_dates.csv').date)
px = yf.download(['SPY','QQQ'], start='2004-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
rows = []
for s in ['SPY','QQQ']:
    r = px[s].pct_change(); m = r.index.isin(f)
    for per, a, b in [('2005-11','2005','2011'), ('2012-19','2012','2019'), ('2020-26','2020','2026')]:
        x = r.loc[a:b].dropna(); mm = x.index.isin(f); i, o = x[mm], x[~mm]
        se = np.sqrt(i.var()/len(i) + o.var()/len(o))
        rows.append(dict(sym=s, period=per, fomc_days=len(i), fomc_bp=round(i.mean()*1e4, 1), other_bp=round(o.mean()*1e4, 1),
                         diff_t=round((i.mean()-o.mean())/se, 2), hit=round((i > 0).mean()*100), sum_pct_yr=round(i.sum()/(int(b)-int(a)+1)*100, 2)))
print(pd.DataFrame(rows).to_markdown(index=False))
