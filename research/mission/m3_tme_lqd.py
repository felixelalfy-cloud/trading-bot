"""12 Dec 2026 (worker): add an IG-corporate month-end sleeve (LQD, same last-3-days window as tme) next to core+tme+auct?
Fixed: w 0.25 and 0.5, cost 0.03%/side. Rule: keep only if Sharpe +0.05 in BOTH 2006-15 and 2016-26. PEAD left out (same in both arms)."""
import sys, os, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, '../../tools'); import core_shadow as cs
from lib import stats
px = yf.download(cs.MRD + cs.ROT + ['LQD', 'AGG'], start='2004-01-01', end='2026-12-12', auto_adjust=True, progress=False)
core, _ = cs.run(px['Close'], px['High'], px['Low'], start='2005-07-01')
C = px['Close']
tme = cs.tme_run(C[['TLT']].rename(columns={'TLT': 'VGLT'}), start='2005-07-01').reindex(core.index).fillna(0)
auct = cs.auct_run(C[['TLT']].rename(columns={'TLT': 'SPTL'}), start='2005-07-01', dates=pd.read_csv('auction_dates_30y.csv').date.tolist()).reindex(core.index).fillna(0)
base = core + tme + auct
rows = []
for sym in ['LQD', 'AGG']:
    one = cs.tme_run(C[[sym]].rename(columns={sym: 'VGLT'}), start='2005-07-01', w=1.0).reindex(core.index).fillna(0)
    for w in [0.25, 0.5]:
        for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
            s0, s1 = stats(base.loc[a:b]), stats((base + w * one).loc[a:b])
            rows.append(dict(sym=sym, w=w, period=per, base=s0['sharpe'], with_=s1['sharpe'], d=round(s1['sharpe'] - s0['sharpe'], 3), dd_base=s0['maxdd'], dd_with=s1['maxdd'], alone=stats(one.loc[a:b])['sharpe']))
D = pd.DataFrame(rows); print(D.to_string())
print('corr LQD window sleeve vs tme', round(np.corrcoef(cs.tme_run(C[['LQD']].rename(columns={'LQD': 'VGLT'}), start='2006-01-01').reindex(tme.loc['2006':].index).fillna(0), tme.loc['2006':])[0, 1], 2))
open('m3_tme_lqd.md', 'w').write('# IG/aggregate month-end add-on next to core+tme+auct (12 Dec 2026)\n\n' + D.to_markdown(index=False) + '\n')
