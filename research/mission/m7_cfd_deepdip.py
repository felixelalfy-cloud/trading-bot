"""M7: fewer, deeper MRD dips on a QQQ CFD for SMALL accounts (fees are per order, so a bigger edge per trade may survive at
1,150-2,000 USD). Grid fixed in advance: IBS cut {0.3, 0.2, 0.1} x RSI2 cut {20, 10, 5} (live = 0.3/20). Exit as live
(signal off). MOC fills, fee USD 1/order, FF+1.5% financing. Pick nothing unless a whole neighbourhood beats live in 2006-15
(unseen) at 1,150 USD. 13 Dec 2026, worker."""
import numpy as np, pandas as pd
from lib import rsi2, stats
ns = {}; exec(open('m7_cfd_engine.py').read().split('rows = []')[0], ns)
C, H, L, R, fl = ns['C'], ns['H'], ns['L'], ns['R'], ns['fl']
c = C['QQQ']; ibs = (c - L['QQQ']) / (H['QQQ'] - L['QQQ']).replace(0, np.nan); r2 = rsi2(c); sma = c.rolling(200).mean()
rows = []
for ib in (0.3, 0.2, 0.1):
    for rc in (20, 10, 5):
        m = ((ibs < ib) | ((r2 < rc) & (c > sma))).astype(float).shift(1).fillna(0)
        for acct in (1150, 2000):
            cs = 1.0 / acct + 0.0001
            x = m * (R['QQQ'] - fl) - m.diff().abs().fillna(0) * cs
            row = dict(ibs=ib, rsi=rc, acct=acct, trades_yr=round(m.diff().clip(lower=0).sum() / (len(m) / 252), 1))
            for per, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]:
                s = stats(x.loc[a:b]); row[f'sharpe {per}'] = s['sharpe']; row[f'cagr {per}'] = s['cagr']
            rows.append(row)
D = pd.DataFrame(rows); o = D.to_markdown(index=False); print(o)
open('m7_cfd_deepdip.md', 'w').write('# MRD-QQQ CFD: deeper dips for small accounts (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n')
