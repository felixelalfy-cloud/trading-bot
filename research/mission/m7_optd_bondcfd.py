"""M7: option D (1,000 EUR, UCITS, frozen rule tools/optd_shadow.py) + overlay of the bond-calendar trades via TLT CFDs
(m7_bond_cfd.py legs, notional 1x / 2x of the account, fees at 1,150 USD). Overlay needs a margin account (CFD margin
~20% of notional, paid from the money-market part). 13 Dec 2026, worker. Periods 2006-15 / 2016-26."""
import sys, os, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import optd_shadow as od
from lib import stats
ns = {}; src = open('m7_bond_cfd.py').read().split('rows = []')[0]; exec(src, ns)
px = yf.download(['QQQ', 'TLT', 'GLD', 'SHY'], start='2004-06-01', end='2026-12-12', auto_adjust=True, progress=False)['Close']
d, _, q = od.run(px, start='2005-07-01')
r, tme, au, dff, nights, idx = ns['r'], ns['tme'], ns['au'], ns['dff'], ns['nights'], ns['idx']
rows = []
for lev in (0, 1, 2):
    if lev:
        N = 1150 * lev; cs = max(1.0, 0.005 * N / 90) / N + 0.0001
        fl = (dff + 0.015) / 360 * nights; fs = -(dff - 0.015) / 360 * nights
        ov = lev * (tme * (r - fl) - tme.diff().abs().fillna(0) * cs + au * (-r - fs) - au.diff().abs().fillna(0) * cs)
    else: ov = 0 * r
    x = d + ov.reindex(d.index).fillna(0)
    row = dict(what='option D' + (f' + bond CFD overlay {lev}x' if lev else ' alone'))
    for per, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]:
        s = stats(x.loc[a:b]); row[f'sharpe {per}'] = s['sharpe']; row[f'cagr {per}'] = s['cagr']; row[f'dd {per}'] = s['maxdd']
    rows.append(row)
for per, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]:
    pass
qs = {p: stats(q.loc[a:b]) for p, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]}
rows.append(dict(what='QQQ buy & hold', **{f'{k} {p}': qs[p][k2] for p in qs for k, k2 in [('sharpe', 'sharpe'), ('cagr', 'cagr'), ('dd', 'maxdd')]}))
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
yr = pd.DataFrame({'optD': d, 'optD+1x': d + (1 * 0 + 0)}).index
open('m7_optd_bondcfd.md', 'w').write('# Option D + bond-calendar CFD overlay (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
