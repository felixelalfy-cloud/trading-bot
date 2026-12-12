"""12 Dec 2026 (worker): auct on 30y yields 1979-2001 (never used; FRED DGS30, no fund-dividend problem).
Window: yield change close day -5 -> close auction day, vs the average 5-day change on all other days."""
import pandas as pd, numpy as np
Y = pd.read_csv('fred_DGS30.csv', index_col=0, parse_dates=True).iloc[:, 0].apply(pd.to_numeric, errors='coerce').dropna()
A = pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date); idx = Y.index
d5 = (Y - Y.shift(5)) * 100
rows = []; inwin = pd.Series(False, index=idx)
W = []
for a in A:
    i = idx.searchsorted(a)
    if i < len(idx) and idx[i] == a and i >= 5: W.append((a, d5.iloc[i])); inwin.iloc[i - 4:i + 1] = True
W = pd.Series(dict(W))
base = d5[~inwin]
for per, a, b in [('1979-89', '1979', '1989'), ('1990-01', '1990', '2001'), ('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
    x = W.loc[a:b]; bb = base.loc[a:b].dropna()
    rows.append(dict(period=per, windows=len(x), window_dy_bp=round(x.mean(), 2), other_5d_dy_bp=round(bb.mean(), 2),
                     t_vs_zero=round(x.mean() / x.std() * np.sqrt(len(x)), 2), t_vs_other=round((x.mean() - bb.mean()) / (x.std() / np.sqrt(len(x))), 2), up_share=round((x > 0).mean(), 2)))
D = pd.DataFrame(rows); print(D.to_string())
open('m3_auction_yield_1979.md', 'w').write('# 30y yield change into 30y auctions, incl. unseen 1979-2001 (12 Dec 2026)\n\n' + D.to_markdown(index=False) + '\n')
