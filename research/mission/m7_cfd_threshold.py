"""M7: CFD engine (m7_cfd_engine.py) by account size - where does it start to beat holding QQQ? 13 Dec 2026, worker.
MOC fills (0 slippage) and +5 bp MRD / +2 bp bond slippage. Unseen 2006-15 is the deciding column."""
import numpy as np, pandas as pd
from lib import stats
ns = {}; exec(open('m7_cfd_engine.py').read().split('rows = []')[0], ns)
m, tme, au, R, fl, fs = ns['m'], ns['tme'], ns['au'], ns['R'], ns['fl'], ns['fs']
rows = []
for acct in (1150, 1500, 2000, 2500, 3000, 4000, 6000):
    for sl_m, sl_b in [(0, 0), (0.0005, 0.0002)]:
        cs = 1.0 / acct + 0.0001
        x = (m * (R['QQQ'] - fl) - m.diff().abs().fillna(0) * (cs + sl_m) + tme * (R['TLT'] - fl) - tme.diff().abs().fillna(0) * (cs + sl_b)
             + au * (-R['TLT'] - fs) - au.diff().abs().fillna(0) * (cs + sl_b))
        row = dict(acct_usd=acct, fill='MOC (close)' if sl_m == 0 else '+5/+2 bp slippage', fee_side_pct=round(cs * 100, 3))
        for per, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]:
            s = stats(x.loc[a:b]); row[f'sharpe {per}'] = s['sharpe']; row[f'cagr {per}'] = s['cagr']
        rows.append(row)
o = pd.DataFrame(rows).to_markdown(index=False); print(o)
open('m7_cfd_threshold.md', 'w').write('# CFD engine by account size (13 Dec 2026)\n\n' + __doc__ + '\n\n' + o + '\n\nQQQ b&h Sharpe 0.62 / 0.85, CAGR 11.7 / 18.1.\n')
