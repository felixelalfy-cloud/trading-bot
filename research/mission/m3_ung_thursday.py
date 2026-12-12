"""UNG Thursday follow-up (12 Dec 2026, worker): out-of-sample on natural gas FUTURES (NG=F, continuous front month, Yahoo) in
2000-2006, before UNG existed (UNG from Apr 2007). EIA weekly gas storage report: Thursdays 10:30 ET since 2002 (AGA report on
Wednesdays before May 2002). Rule fixed by m3_eia_day.md: Thursday vs other weekdays. Roll days add noise (front-month jumps),
so also show the median. Pass = Thursday weakest with t <= -2 in 2002-06 (unseen)."""
import numpy as np, pandas as pd, yfinance as yf
ng = yf.download('NG=F', start='2000-08-01', end='2026-12-12', auto_adjust=True, progress=False)['Close'].squeeze()
r = np.log(ng).diff().dropna(); r = r[r.abs() < 0.25]                      # drop extreme roll artefacts
rows = []
for per, a, b in [('2000-01 (AGA Wed)', '2000', '2001'), ('2002-06 (unseen, EIA Thu)', '2002-06', '2006'), ('2007-16', '2007', '2016'), ('2017-26', '2017', '2026')]:
    x = r.loc[a:b]
    for wd in range(5):
        i, o = x[x.index.weekday == wd], x[x.index.weekday != wd]; se = np.sqrt(i.var() / len(i) + o.var() / len(o))
        rows.append(dict(per=per, weekday='MonTueWedThuFri'[wd * 3:wd * 3 + 3], n=len(i), mean_bp=round(i.mean() * 1e4, 1), med_bp=round(i.median() * 1e4, 1), diff_t=round((i.mean() - o.mean()) / se, 2)))
t = pd.DataFrame(rows); print(t.pivot_table(index='weekday', columns='per', values='diff_t', sort=False).to_markdown())
print(); print(t.pivot_table(index='weekday', columns='per', values='mean_bp', sort=False).to_markdown())
