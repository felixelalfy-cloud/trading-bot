"""17 Dec 2026 (worker, run N): independent re-test of the LIVE PEAD rule on a broad universe with a NEW surprise source (Nasdaq
earnings history, m3_sue_broad.py data). Live rule: reaction-day gap >= 5% that holds, EPS surprise > 0, buy ~15:50 on the reaction
day, hold 40 trading days, 10% if strong (gap >= 10% or surprise >= 10%) else 5%. Proxy here (no open prices in the cache): reaction-day
close-to-close return >= 5% (the 'held gap'), surprise > 0, entry at the reaction-day close. Release time is not in the data, so the
rule is causal and sequential: if the release-date close-to-close move is >= 5% -> enter that close; else if the next day's move is
>= 5% -> enter the next close (after-hours reporters). Universe as m3_sue_broad (>= 5 estimates,
>= $5, >= $10M/day). Excess vs SPY over 40 days, cost 0.20% round trip, t clustered by month. Split by in-live-list vs other names,
and by period 2011-18 / 2019-26 / 2022-26."""
import os, json, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(H))
src = open(os.path.join(H, 'm3_sue_broad.py')).read().split('rows = []')[0]
g = {'__file__': os.path.join(H, 'm3_sue_broad.py')}; exec(src, g)
E, C, DV, idx, spy = g['E'], g['C'], g['DV'], g['idx'], g['spy']
cfg = json.load(open(os.path.join(ROOT, 'research/brute/live_tomorrow.json')))
live = {s for st in cfg['strategies'] if st['kind'] == 'pead' for s in st['symbols']}
rows = []
for r in E.itertuples():
    s = r.sym
    if s not in C.columns or not (r.spv > 0): continue
    j0 = idx.searchsorted(r.date)
    if j0 < 1 or j0 + 41 >= len(idx) or idx[j0] != r.date: continue
    c = C[s]; j = None
    for jj in (j0, j0 + 1):
        if c.iloc[jj] / c.iloc[jj - 1] - 1 >= 0.05: j = jj; break
    if j is None: continue
    p_1, p0, p40 = c.iloc[j - 1], c.iloc[j], c.iloc[j + 40]
    if not (p_1 >= 5) or np.isnan(p0) or np.isnan(p40) or not (DV[s].iloc[j - 1] >= 1e7): continue
    react = p0 / p_1 - 1
    rows.append(dict(sym=s, d=idx[j], react=react, sp=r.spv, strong=(react >= 0.10) or (r.spv >= 10), live=s in live,
                     ex=(p40 / p0 - 1) - (spy.iloc[j + 40] / spy.iloc[j] - 1) - 0.002))
X = pd.DataFrame(rows); X['m'] = X.d.dt.to_period('M')
def clus(x):
    m = x.groupby(X.loc[x.index, 'm']).mean(); return round(x.mean() * 100, 2), round(m.mean() / m.std() * len(m) ** .5, 2), len(x)
out = []
for per, a, b in [('2011-18', '2011', '2018'), ('2019-26', '2019', '2026'), ('2022-26', '2022', '2026')]:
    x = X[(X.d >= a) & (X.d <= b + '-12-31')]
    for lab, m in [('all', x.index == x.index), ('live list', x.live), ('other names', ~x.live), ('strong', x.strong), ('weak', ~x.strong)]:
        mu, t, n = clus(x[m].ex); out.append(dict(period=per, group=lab, n=n, net_excess_40d_pct=mu, t=t))
T = pd.DataFrame(out); print(T.to_string())
yr = X.groupby(X.d.dt.year).ex.agg(['mean', 'count']); yr['mean'] = (yr['mean'] * 100).round(2)
open(os.path.join(H, 'm3_pead_broad.md'), 'w').write('# Live PEAD rule on a broad universe, Nasdaq surprises (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False)
    + '\n\n## per year (net %, n)\n\n' + yr.to_markdown() + '\n')
print(yr.to_string())
# live list x strength (added after the first look; descriptive)
x2 = []
for per, a, b in [('2011-18', '2011', '2018'), ('2019-26', '2019', '2026'), ('2022-26', '2022', '2026')]:
    x = X[(X.d >= a) & (X.d <= b + '-12-31') & X.live]
    for lab, m in [('live strong', x.strong), ('live weak', ~x.strong)]:
        mu, t, n = clus(x[m].ex); x2.append(dict(period=per, group=lab, n=n, net_excess_40d_pct=mu, t=t))
T2 = pd.DataFrame(x2); print(T2.to_string())
open(os.path.join(H, 'm3_pead_broad.md'), 'a').write('\n## Live list by strength (descriptive, added after the first look)\n\n' + T2.to_markdown(index=False) + '\n')
