"""12 Dec 2026 (worker): tme sleeve instrument: VGLT 0.5 (live) vs EDV 0.5 (extended-duration STRIPS, ~1.6x the duration at the
same gross -> the 1.9x gross cap binds less than raising the VGLT weight) vs VGLT 1.0. New reason to revisit the size: tme
confirmed on yields 1986-2026 (m3_tme_yield_1962.md). Next to core (MRD + 0.5 ROT) + auct. TLT stands in for VGLT before 2009."""
import sys, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, '../../tools'); import core_shadow as cs
from lib import stats
px = yf.download(cs.MRD + cs.ROT + ['EDV', 'VGLT'], start='2004-01-01', end='2026-12-12', auto_adjust=True, progress=False)
core, w = cs.run(px['Close'], px['High'], px['Low'], start='2007-01-01')
C = px['Close']
auct = cs.auct_run(C[['TLT']].rename(columns={'TLT': 'SPTL'}), start='2007-01-01', dates=pd.read_csv('auction_dates_30y.csv').date.tolist()).reindex(core.index).fillna(0)
def tm(sym, wt): return cs.tme_run(C[[sym]].rename(columns={sym: 'VGLT'}), start='2007-01-01', w=wt).reindex(core.index).fillna(0)
arms = {'none': 0 * core, 'VGLT 0.5 (live)': tm('TLT', 0.5), 'EDV 0.5': tm('EDV', 0.5), 'VGLT 1.0': tm('TLT', 1.0)}
rows = []
for nm, t in arms.items():
    for per, a, b in [('2007-15', '2007', '2015'), ('2016-26', '2016', '2026')]:
        s = stats((core + auct + t).loc[a:b]); rows.append(dict(tme=nm, period=per, **s, tme_alone=stats(t.loc[a:b])['sharpe'] if nm != 'none' else None))
D = pd.DataFrame(rows); print(D.to_string())
g = w.abs().sum(axis=1); ym = g.index.to_period('M'); rank = pd.Series(1, index=g.index).groupby(ym).cumsum(); cnt = pd.Series(1, index=g.index).groupby(ym).transform('sum')
gw = g[(cnt - rank) < 3]
print('core gross in tme windows: mean %.2f, share > 1.4 (VGLT 0.5 fits, 1.0 does not): %.2f' % (gw.mean(), (gw > 1.4).mean()))
open('m4_tme_edv.md', 'w').write('# tme instrument/size: VGLT 0.5 vs EDV 0.5 vs VGLT 1.0 (12 Dec 2026)\n\n' + D.to_markdown(index=False) + f'\n\ncore gross in tme windows: mean {gw.mean():.2f}, share > 1.4: {(gw > 1.4).mean():.2f}\n')
