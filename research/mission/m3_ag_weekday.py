"""Weekday / report-day check for grain ETFs and other commodities (12 Dec 2026, worker), following the UNG Thursday hint.
CORN / WEAT / SOYB (USDA crop progress Mon in season, export sales Thu), USO (EIA Wed), GLD, CPER, DBA. Halves 2011-18 / 2019-26.
Only a weekday that is the outlier in BOTH halves with |t| >= 2 counts."""
import numpy as np, pandas as pd, yfinance as yf
S = ['CORN', 'WEAT', 'SOYB', 'DBA', 'USO', 'GLD', 'CPER', 'UNG']
px = yf.download(S, start='2010-09-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
rows = []
for s in S:
    r = px[s].pct_change().dropna()
    for per, a, b in [('2011-18', '2011', '2018'), ('2019-26', '2019', '2026')]:
        x = r.loc[a:b]
        for wd in range(5):
            i, o = x[x.index.weekday == wd], x[x.index.weekday != wd]
            rows.append(dict(sym=s, per=per, wd='MonTueWedThuFri'[wd * 3:wd * 3 + 3], t=round((i.mean() - o.mean()) / np.sqrt(i.var() / len(i) + o.var() / len(o)), 2)))
t = pd.DataFrame(rows).pivot_table(index=['sym', 'wd'], columns='per', values='t', sort=False)
print(t.to_markdown())
hit = t[((t['2011-18'] >= 2) & (t['2019-26'] >= 2)) | ((t['2011-18'] <= -2) & (t['2019-26'] <= -2))]
print('\nsame sign |t|>=2 both:', len(hit)); print(hit.to_markdown() if len(hit) else '')
