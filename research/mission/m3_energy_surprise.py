"""17 Dec 2026 (worker, run N): energy inventory SURPRISES (actual - consensus, Nasdaq economic calendar econ_us.csv).
Crude Oil Inventories (Wed 10:30) -> USO; Natural Gas Storage (Thu 10:30) -> UNG. Bigger build than expected = bearish.
z = surprise / expanding std (>= 20 past obs). Tests per period 2011-18 / 2019-26: same-day reaction (close d-1 -> d) and DRIFT
from the close of d to the close of d+1 and d+3 (what a 15:50 engine could trade). Pass = drift slope |t| >= 2, same sign, both periods."""
import re, warnings, numpy as np, pandas as pd, yfinance as yf
warnings.filterwarnings('ignore')
E = pd.read_csv('econ_us.csv')
def num(x):
    if not isinstance(x, str): return np.nan
    m = re.match(r'^\s*(-?[\d.]+)\s*([KMB]?)', x.replace(',', '')); 
    return float(m.group(1)) * {'K': 1e3, 'M': 1e6, 'B': 1e9}.get(m.group(2), 1) if m else np.nan
px = yf.download(['USO', 'UNG'], start='2010-01-01', end='2026-12-17', auto_adjust=True, progress=False)['Close']
rows = []
for ev, asset in [('Crude Oil Inventories', 'USO'), ('Natural Gas Storage', 'UNG')]:
    x = E[E.event.str.strip() == ev].copy(); x['a'], x['c'] = x.actual.map(num), x.consensus.map(num)
    x = x.dropna(subset=['a', 'c']); x['date'] = pd.to_datetime(x.date); x = x.drop_duplicates('date').sort_values('date')
    x['s'] = x.a - x.c; x['z'] = (x.s / x.s.shift(1).expanding(20).std()).clip(-4, 4); x = x.dropna(subset=['z']).set_index('date')
    p = px[asset]; r0 = p.pct_change(); f1 = p.shift(-1) / p - 1; f3 = p.shift(-3) / p - 1
    for per, a, b in [('2011-18', '2011', '2018'), ('2019-26', '2019', '2026')]:
        z = x.z.loc[a:b]
        for lab, y in [('react d', r0), ('drift d+1', f1), ('drift d+3', f3)]:
            yy = y.reindex(z.index); ok = yy.notna(); zz, yv = z[ok], yy[ok] * 1e4
            bb = np.polyfit(zz, yv, 1); e = yv - np.polyval(bb, zz); se = np.sqrt(e.var() / ((zz - zz.mean()) ** 2).sum())
            rows.append(dict(event=ev, asset=asset, period=per, horizon=lab, n=int(ok.sum()), bp_per_z=round(bb[0], 1), t=round(bb[0] / se, 2)))
T = pd.DataFrame(rows); print(T.to_string())
open('m3_energy_surprise.md', 'w').write('# Energy inventory surprises (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + T.to_markdown(index=False) + '\n')
