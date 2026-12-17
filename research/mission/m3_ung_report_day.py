"""17 Dec 2026 (worker, run N): re-check of the WATCH item 'short UNG on gas-storage-report day' with release DATES from the Nasdaq
economic calendar (econ_us.csv 'Natural Gas Storage'; holiday weeks move the day). Report-day UNG return (close d-1 -> close d) vs
all other days; short sleeve = short from the close before to the close of the report day, 0.03%/side. Periods 2011-18 / 2019-26 / 2023-26.
Note: calendar coverage thins after 2018 -> also the plain-Thursday version for comparison."""
import numpy as np, pandas as pd, yfinance as yf
from lib import stats
E = pd.read_csv('econ_us.csv'); d = pd.to_datetime(E[E.event.str.strip() == 'Natural Gas Storage'].date).drop_duplicates()
u = yf.download(['UNG'], start='2010-01-01', end='2026-12-17', auto_adjust=True, progress=False)['Close'].squeeze().pct_change()
rows = []
for lab, mask in [('calendar dates', u.index.isin(d)), ('every Thursday', u.index.weekday == 3)]:
    m = pd.Series(mask, index=u.index)
    for per, a, b in [('2011-18', '2011', '2018'), ('2019-26', '2019', '2026'), ('2023-26', '2023', '2026')]:
        x, mm = u.loc[a:b].dropna(), m.loc[a:b]
        mm = mm.reindex(x.index)
        w, o = x[mm], x[~mm]
        t = (w.mean() - o.mean()) / np.sqrt(w.var() / len(w) + o.var() / len(o))
        sl = (-x).where(mm, 0) - 0.0006 * mm
        rows.append(dict(version=lab, period=per, n=int(mm.sum()), day_bp=round(w.mean() * 1e4, 1), other_bp=round(o.mean() * 1e4, 1), diff_t=round(t, 2), short_sleeve_sharpe=stats(sl)['sharpe']))
T = pd.DataFrame(rows); print(T.to_string())
open('m3_ung_report_day.md', 'w').write('# UNG on gas-storage report days (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
