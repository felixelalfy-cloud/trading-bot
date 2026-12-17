"""17 Dec 2026 (worker, run N): follow-up of m3_pead_broad.md for the peadw sleeve (239 other large caps, STRONG events only) and the
strong events of both lists, same independent Nasdaq data and causal proxy. Also: strong events by move size (5-10% move with
surprise >= 10% vs move >= 10%), to see which part of 'strong' carries the edge."""
import os, json, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(H))
src = open(os.path.join(H, 'm3_pead_broad.py')).read().split('X = pd.DataFrame(rows)')[0]
g = {'__file__': os.path.join(H, 'm3_pead_broad.py')}; exec(src, g)
X = pd.DataFrame(g['rows']); X['m'] = X.d.dt.to_period('M')
cfg = json.load(open(os.path.join(ROOT, 'research/brute/live_tomorrow.json')))
wide = {s for st in cfg['strategies'] if st['id'] == 'peadw' for s in st['symbols']}
X['wide'] = X.sym.isin(wide)
def clus(x):
    if len(x) < 10: return None, None, len(x)
    m = x.groupby(X.loc[x.index, 'm']).mean(); return round(x.mean() * 100, 2), round(m.mean() / m.std() * len(m) ** .5, 2), len(x)
out = []
for per, a, b in [('2011-18', '2011', '2018'), ('2019-26', '2019', '2026'), ('2022-26', '2022', '2026')]:
    x = X[(X.d >= a) & (X.d <= b + '-12-31')]
    for lab, m in [('peadw list strong', x.wide & x.strong), ('live list strong', x.live & x.strong), ('both lists strong', (x.wide | x.live) & x.strong),
                   ('both: move>=10%', (x.wide | x.live) & (x.react >= 0.10)), ('both: move 5-10% & sp>=10', (x.wide | x.live) & (x.react < 0.10) & (x.sp >= 10)),
                   ('rest of market strong', ~(x.wide | x.live) & x.strong)]:
        mu, t, n = clus(x[m].ex); out.append(dict(period=per, group=lab, n=n, net_excess_40d_pct=mu, t=t))
T = pd.DataFrame(out); print(T.to_string())
open(os.path.join(H, 'm3_peadw_broad.md'), 'w').write('# peadw + strong PEAD events on independent data (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
pead_only = {s for st in cfg['strategies'] if st['id'] == 'pead' for s in st['symbols']}
X['po'] = X.sym.isin(pead_only)
o2 = []
for per, a, b in [('2011-18', '2011', '2018'), ('2019-26', '2019', '2026'), ('2022-26', '2022', '2026')]:
    x = X[(X.d >= a) & (X.d <= b + '-12-31')]
    for lab, m in [('pead-only list strong', x.po & x.strong), ('pead-only list weak', x.po & ~x.strong), ('peadw list weak (not traded)', x.wide & ~x.strong)]:
        mu, t, n = clus(x[m].ex); o2.append(dict(period=per, group=lab, n=n, net_excess_40d_pct=mu, t=t))
T2 = pd.DataFrame(o2); print(T2.to_string())
open(os.path.join(H, 'm3_peadw_broad.md'), 'a').write('\nNOTE: in m3_pead_broad.md "live list" = pead + peadw names (both are kind pead). Split:\n\n' + T2.to_markdown(index=False) + '\n')
