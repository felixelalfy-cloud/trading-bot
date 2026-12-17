"""tme on yields (17 Dec 2026, run H): does the month-end yield drop hold on the 5y (M7 futures route uses 5YY) when the long end
(TLT) was weak in 2022-26? Change in yield (bp) over the last 3 trading days of each month, FRED DGS5 / DGS30. Negative = bonds up."""
import os, io, subprocess, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
t = subprocess.run(['curl', '-s', 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS5,DGS30'], capture_output=True, text=True).stdout
Y = pd.read_csv(io.StringIO(t), index_col=0, parse_dates=True).apply(pd.to_numeric, errors='coerce').dropna()
Y = Y[Y.index < '2026-12-01']
ym = Y.index.to_period('M'); pos = pd.Series(range(len(Y)), index=Y.index).groupby(ym).transform(lambda s: s.max() - s)
rows = []
for p, g in Y.groupby(ym):
    if len(g) < 5: continue
    i_end = Y.index.get_loc(g.index[-1]); i0 = i_end - 3
    rows.append(dict(m=p, d5=(Y.iloc[i_end, 0] - Y.iloc[i0, 0]) * 100, d30=(Y.iloc[i_end, 1] - Y.iloc[i0, 1]) * 100))
D = pd.DataFrame(rows).set_index('m')
out = ['# tme on 5y vs 30y yields, recent years (17 Dec 2026, run H)\n', 'Yield change bp over the last 3 trading days of each month (negative = bond prices up). FRED DGS5/DGS30.\n',
       '| period | n | 5y mean bp | 5y t | 5y down % | 30y mean bp | 30y t |', '|---|---|---|---|---|---|---|']
tt = lambda x: x.mean() / x.std() * np.sqrt(len(x))
for lo, hi in [('1986', '2005'), ('2006', '2015'), ('2016', '2021'), ('2022', '2026'), ('2026', '2026')]:
    s = D.loc[lo:hi]
    out.append(f'| {lo}-{hi} | {len(s)} | {s.d5.mean():+.2f} | {tt(s.d5):+.2f} | {(s.d5<0).mean()*100:.0f} | {s.d30.mean():+.2f} | {tt(s.d30):+.2f} |')
open(os.path.join(HERE, 'm7_tme_5y_recent.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
