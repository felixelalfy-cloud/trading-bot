"""17 Dec 2026 (worker, run N): earnings BIG-MOVE drift on the broad universe (m3_pead_broad.py events, Nasdaq surprise > 0):
reaction move >= 10% vs 5-10%, by list (pead names / peadw names / rest), 40-day net excess vs SPY, t clustered by month."""
import os, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(H, 'm3_peadw_broad.py')).read().split("def clus")[0]
g = {'__file__': os.path.join(H, 'm3_peadw_broad.py')}; exec(src, g)
X, cfg = g['X'], g['cfg']
po = {s for st in cfg['strategies'] if st['id'] == 'pead' for s in st['symbols']}
X['lst'] = np.where(X.sym.isin(po), 'pead', np.where(X.wide, 'peadw', 'rest'))
out = []
for per, a, b in [('2011-18', '2011', '2018'), ('2019-26', '2019', '2026')]:
    x = X[(X.d >= a) & (X.d <= b + '-12-31')]
    for l in ['pead', 'peadw', 'rest']:
        for lab, m in [('move>=10%', x.react >= 0.10), ('move>=15%', x.react >= 0.15), ('move 5-10%', x.react < 0.10)]:
            y = x[(x.lst == l) & m]
            if len(y) < 10: continue
            mm = y.groupby('m').ex.mean()
            out.append(dict(period=per, list=l, group=lab, n=len(y), net_pct=round(y.ex.mean() * 100, 2), median=round(y.ex.median() * 100, 2), t=round(mm.mean() / mm.std() * len(mm) ** .5, 2)))
T = pd.DataFrame(out); print(T.to_string())
open(os.path.join(H, 'm3_bigmove_broad.md'), 'w').write('# Earnings big-move drift, broad universe (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
