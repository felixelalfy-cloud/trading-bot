"""Sensitivity of the TLT-CFD bond-calendar overlay (1,150 USD, 1x) to costs: financing spread 1.5% / 3%, half-spread 1 / 3 bp,
min fee 1 / 2 USD; plus per-year table for the base case. 13 Dec 2026, worker."""
import numpy as np, pandas as pd
from lib import stats
ns = {}; exec(open('m7_bond_cfd.py').read().split('rows = []')[0], ns)
r, tme, au, dff, nights = ns['r'], ns['tme'], ns['au'], ns['dff'], ns['nights']
def leg(fs_sp=0.015, hs=0.0001, minfee=1.0, N=1150):
    cs = minfee / N + hs; fl = (dff + fs_sp) / 360 * nights; fsh = -(dff - fs_sp) / 360 * nights
    return tme * (r - fl) - tme.diff().abs().fillna(0) * cs + au * (-r - fsh) - au.diff().abs().fillna(0) * cs
rows = []
for fs_sp in (0.015, 0.03):
    for hs in (0.0001, 0.0003):
        for mf in (1.0, 2.0):
            x = leg(fs_sp, hs, mf); row = dict(fin_spread=fs_sp, half_spread_bp=hs * 1e4, min_fee=mf)
            for per, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]:
                s = stats(x.loc[a:b]); row[f'sharpe {per}'] = s['sharpe']; row[f'cagr {per}'] = s['cagr']
            rows.append(row)
base = leg(); yr = (1 + base.loc['2006':]).groupby(base.loc['2006':].index.year).prod().sub(1).mul(100).round(1)
o = pd.DataFrame(rows).to_markdown(index=False); print(o); print(yr.to_dict())
open('m7_bond_cfd_sens.md', 'w').write('# TLT-CFD bond-calendar trades: cost sensitivity (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o +
    f"\n\nBase case per year (%): {yr.to_dict()}\nYears up: {(yr > 0).sum()} of {len(yr)}\n")
