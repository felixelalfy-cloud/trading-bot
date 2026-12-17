"""17 Dec 2026 (worker, run N): earnings-surprise drift by analyst coverage (Hong-Lim-Stein: news travels slowly in neglected stocks).
Same data/universe/entry as m3_sue_broad.py, but split BEAT-MISS by # estimates: 5-7 (low), 8-14, >= 15 (high). Also gap-like proxy:
BEAT with day-after move >= +5%. 60-day excess vs SPY, 0.20% round trip, t clustered by month."""
import os, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(H, 'm3_sue_broad.py')).read().split('rows = []')[0]
g = {'__file__': os.path.join(H, 'm3_sue_broad.py')}; exec(src, g)
E, C, DV, idx, spy = g['E'], g['C'], g['DV'], g['idx'], g['spy']
rows = []
for r in E.itertuples():
    s = r.sym
    if s not in C.columns: continue
    j = idx.searchsorted(r.date) + 1
    if j + 60 >= len(idx) or j < 2: continue
    c = C[s]; p0, p1 = c.iloc[j], c.iloc[j + 60]
    if not (p0 >= 5) or np.isnan(p1) or not (DV[s].iloc[j - 1] >= 1e7): continue
    mv = p0 / c.iloc[j - 2] - 1
    rows.append(dict(d=idx[j], sp=r.spv, n=r.nv, mv=mv, ex=(p1 / p0 - 1) - (spy.iloc[j + 60] / spy.iloc[j] - 1) - 0.002))
X = pd.DataFrame(rows).dropna(); X['m'] = X.d.dt.to_period('M')
X['cov'] = pd.cut(X.n, [4, 7, 14, 999], labels=['low 5-7', 'mid 8-14', 'high 15+'])
out = []
for per, a, b in [('2011-18', '2011', '2018'), ('2019-26', '2019', '2026')]:
    x = X[(X.d >= a) & (X.d <= b + '-12-31')]
    for cv in ['low 5-7', 'mid 8-14', 'high 15+']:
        y = x[x['cov'] == cv]
        bm = (y[y.sp >= 10].groupby('m').ex.mean() - y[y.sp <= -10].groupby('m').ex.mean()).dropna()
        bg = y[(y.sp > 0) & (y.mv >= 0.05)]; mm = bg.groupby('m').ex.mean()
        out.append(dict(period=per, coverage=cv, n=len(y), beat_minus_miss_pct=round(bm.mean() * 100, 2), bm_t=round(bm.mean() / bm.std() * len(bm) ** .5, 2),
                        beat_and_up5_n=len(bg), beat_up5_net_pct=round(bg.ex.mean() * 100, 2), bu_t=round(mm.mean() / mm.std() * len(mm) ** .5, 2)))
T = pd.DataFrame(out); print(T.to_string())
open(os.path.join(H, 'm3_sue_coverage.md'), 'w').write('# Surprise drift by analyst coverage (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
