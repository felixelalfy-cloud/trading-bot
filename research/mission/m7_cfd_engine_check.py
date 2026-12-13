"""Adversarial checks of the CFD engine (m7_cfd_engine.py), 3,000 USD (13 Dec 2026, worker):
(a) +5 bp slippage per MRD side (15:50 entry vs close) and +2 bp per bond side; (b) MRD-QQQ in 2000-05 (dot-com, before TLT);
(c) month-block bootstrap of 2006-15: P(Sharpe < 0.5); (d) 2006-15 t-stat; (e) how many orders per year (manual workload)."""
import numpy as np, pandas as pd
from lib import stats
ns = {}; exec(open('m7_cfd_engine.py').read().split('rows = []')[0], ns)
m, tme, au, R, fl, fs = ns['m'], ns['tme'], ns['au'], ns['R'], ns['fl'], ns['fs']
acct = 3000; cs = 1.0 / acct + 0.0001
def eng(sl_m=0.0, sl_b=0.0):
    mrd = m * (R['QQQ'] - fl) - m.diff().abs().fillna(0) * (cs + sl_m)
    bond = tme * (R['TLT'] - fl) - tme.diff().abs().fillna(0) * (cs + sl_b) + au * (-R['TLT'] - fs) - au.diff().abs().fillna(0) * (cs + sl_b)
    return mrd, bond
out = []
for nm, (a1, a2) in [('base', (0, 0)), ('+5bp MRD, +2bp bond slippage', (0.0005, 0.0002)), ('+10bp MRD, +5bp bond', (0.001, 0.0005))]:
    mrd, bond = eng(a1, a2); x = mrd + bond
    row = dict(case=nm)
    for per, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]:
        s = stats(x.loc[a:b]); row[f'sharpe {per}'] = s['sharpe']; row[f'cagr {per}'] = s['cagr']; row[f't {per}'] = s['t']
    out.append(row)
mrd, bond = eng(0.0005, 0.0002)
dc = stats(mrd.loc['2000':'2005']); q = stats(R['QQQ'].loc['2000':'2005'])
x = (mrd + bond).loc['2006':'2015']; mo = [g for _, g in x.groupby(x.index.to_period('M'))]
rng = np.random.default_rng(0); sh = []
for _ in range(2000):
    s = pd.concat([mo[i] for i in rng.integers(0, len(mo), len(mo))]); sh.append(s.mean() / s.std() * 252 ** .5)
sh = np.array(sh)
orders = (m.diff().abs() + tme.diff().abs() + au.diff().abs()).loc['2016':'2026']; opy = orders.groupby(orders.index.year).sum().mean()
mdays = m.loc['2016':'2026'].diff().abs().groupby(m.loc['2016':'2026'].index.year).sum().mean() / 2
md = ['# CFD engine: adversarial checks (13 Dec 2026)', '', __doc__, '', pd.DataFrame(out).to_markdown(index=False), '',
      f"(b) MRD-QQQ CFD with slippage 2000-05: Sharpe {dc['sharpe']}, CAGR {dc['cagr']}%, max DD {dc['maxdd']}% (QQQ b&h Sharpe {q['sharpe']}, DD {q['maxdd']}%)",
      f"(c) bootstrap 2006-15 (with slippage), months resampled: median Sharpe {np.median(sh):.2f}, p5 {np.percentile(sh, 5):.2f}, P(Sharpe < 0.5) {np.mean(sh < 0.5):.0%}, P(< 0) {np.mean(sh < 0):.1%}",
      f"(e) orders per year 2016-26: ~{opy:.0f} (MRD round trips ~{mdays:.0f}/yr, each needs an order at ~15:50 NY = 21:50 Berlin)"]
open('m7_cfd_engine_check.md', 'w').write('\n'.join(md)); print('\n'.join(md[4:]))
