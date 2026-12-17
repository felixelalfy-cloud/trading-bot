"""17 Dec 2026 (worker, run N): per-year table of the engine CORE (MRD + 0.5 ROT + 0.5 tme + 0.5 auct; PEAD left out = honest base)
from tools/core_shadow.py with prices to 16 Dec 2026, vs QQQ buy & hold, cost 0.03%/side. Shows what the paper engine would have made
each year incl. 2026 YTD (the engine itself was off most of Dec)."""
import os, sys, numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(H)), 'tools'))
import core_shadow as cs
from lib import stats
px = yf.download(cs.MRD + cs.ROT + ['VGLT', 'SPTL'], start='2004-01-01', end='2026-12-17', auto_adjust=True, progress=False)
C, Hh, L = px['Close'], px['High'], px['Low']
core, _ = cs.run(C, Hh, L, start='2005-07-01')
tme = cs.tme_run(C[['TLT']].rename(columns={'TLT': 'VGLT'}), start='2005-07-01').reindex(core.index).fillna(0)
auct = cs.auct_run(C[['TLT']].rename(columns={'TLT': 'SPTL'}), start='2005-07-01', dates=pd.read_csv(os.path.join(H, 'auction_dates_30y.csv')).date.tolist()).reindex(core.index).fillna(0)
eng = core + tme + auct
q = C['QQQ'].pct_change().reindex(eng.index).fillna(0)
yr = pd.DataFrame({'engine_core_%': eng.groupby(eng.index.year).apply(lambda r: ((1 + r).prod() - 1) * 100),
                   'QQQ_%': q.groupby(q.index.year).apply(lambda r: ((1 + r).prod() - 1) * 100),
                   'engine_maxDD_%': eng.groupby(eng.index.year).apply(lambda r: stats(r)['maxdd'] if len(r) > 50 else None)}).round(1)
print(yr.to_string())
tot = dict(cagr=stats(eng.loc['2006':])['cagr'], sharpe=stats(eng.loc['2006':])['sharpe'], maxdd=stats(eng.loc['2006':])['maxdd'],
           qqq_cagr=stats(q.loc['2006':])['cagr'], qqq_maxdd=stats(q.loc['2006':])['maxdd'], years_beat_qqq=int((yr['engine_core_%'] > yr['QQQ_%']).loc[2006:].sum()))
print(tot)
open(os.path.join(H, 'm4_core_years.md'), 'w').write('# Engine core per year incl. 2026 YTD (17 Dec 2026, run N)\n\n' + __doc__ + '\n\n' + yr.to_markdown() + '\n\n2006-26: ' + str(tot) + '\n')
