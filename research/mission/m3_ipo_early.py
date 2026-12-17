"""17 Dec 2026 (worker, run N): early IPO drift. Buy at the close of the 1st (or 5th) trading day, hold 20 trading days, vs IWM.
Split by first-day pop (close / offer - 1): < 0, 0-25%, >= 25%. Data: Nasdaq IPO calendar + yfinance (m3_ipo_lockup universe).
Survivorship: IPOs without Yahoo data drop (later delisted/renamed) - smaller bias at a 1-month horizon than in m3_ipo_longrun.
Cost 0.30% round trip (new listings have wide spreads). Pass = mean net excess > 0 with t >= 2 in both 2010-17 and 2018-26."""
import os, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(H, 'm3_ipo_lockup.py')).read().split("idx = C.index")[0]
g = {'__file__': os.path.join(H, 'm3_ipo_lockup.py')}; exec(src, g)
U, C = g['U'], g['C']; idx = C.index; b = C['IWM']
rows = []
for r in U.itertuples():
    s = r.sym
    if s not in C.columns: continue
    p = C[s].dropna()
    if not len(p) or abs((p.index[0] - r.date).days) > 5: continue
    j0 = idx.get_loc(p.index[0])
    pop = p.iloc[0] / r.px - 1 if r.px > 0 else np.nan
    for start in (0, 4):
        j = j0 + start
        if j + 20 >= len(idx) or np.isnan(C[s].iloc[j + 20]): continue
        ex = C[s].iloc[j + 20] / C[s].iloc[j] - 1 - (b.iloc[j + 20] / b.iloc[j] - 1) - 0.003
        rows.append(dict(sym=s, d=idx[j], start=start + 1, pop=pop, ex=ex))
X = pd.DataFrame(rows); X['m'] = X.d.dt.to_period('M')
X['popg'] = pd.cut(X['pop'], [-9, 0, 0.25, 99], labels=['pop<0', 'pop 0-25%', 'pop>=25%'])
out = []
for per, a, bb in [('2010-17', '2010', '2017'), ('2018-26', '2018', '2026')]:
    x = X[(X.d >= a) & (X.d <= bb + '-12-31')]
    for st in (1, 5):
        for lab in ['all', 'pop<0', 'pop 0-25%', 'pop>=25%']:
            y = x[(x.start == st) & ((x.popg == lab) if lab != 'all' else True)]
            if len(y) < 15: continue
            mm = y.groupby('m').ex.mean()
            out.append(dict(period=per, entry_day=st, group=lab, n=len(y), net_excess_pct=round(y.ex.mean() * 100, 2), median_pct=round(y.ex.median() * 100, 2),
                            t_month=round(mm.mean() / mm.std() * len(mm) ** .5, 2)))
T = pd.DataFrame(out); print(T.to_string())
open(os.path.join(H, 'm3_ipo_early.md'), 'w').write('# Early IPO drift (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
