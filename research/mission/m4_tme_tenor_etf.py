"""13 Dec 2026 (worker): tme instrument by tenor at equal risk. Yields say the month-end drop is as large (in bp) at 5y as at
30y, so per unit of risk intermediate bonds may be better. Next to core (MRD + 0.5 ROT) + auct, 2006-15 / 2016-26:
VGLT/TLT 0.5 (live) vs IEF 1.0 vs IEI 1.5 vs a mix 0.25 TLT + 0.5 IEF. Rule: change only if engine Sharpe +0.05 in both halves."""
import sys, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, '../../tools'); import core_shadow as cs
from lib import stats
px = yf.download(cs.MRD + cs.ROT + ['IEF', 'IEI'], start='2004-01-01', end='2026-12-12', auto_adjust=True, progress=False)
core, _ = cs.run(px['Close'], px['High'], px['Low'], start='2005-07-01'); C = px['Close']
auct = cs.auct_run(C[['TLT']].rename(columns={'TLT': 'SPTL'}), start='2005-07-01', dates=pd.read_csv('auction_dates_30y.csv').date.tolist()).reindex(core.index).fillna(0)
def tm(sym, w): return cs.tme_run(C[[sym]].rename(columns={sym: 'VGLT'}), start='2005-07-01', w=w).reindex(core.index).fillna(0)
V = {'TLT 0.5 (live)': tm('TLT', 0.5), 'IEF 1.0': tm('IEF', 1.0), 'IEI 1.5': tm('IEI', 1.5), 'TLT 0.25 + IEF 0.5': tm('TLT', 0.25) + tm('IEF', 0.5)}
rows = []
for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026')]:
    for k, s in V.items():
        st = stats((core + auct + s).loc[a:b]); al = stats(s.loc[a:b])
        rows.append(dict(period=per, tme=k, engine_sharpe=st['sharpe'], engine_dd=st['maxdd'], sleeve_sharpe=al['sharpe'], sleeve_pct_yr=round(s.loc[a:b].mean() * 25200, 2)))
D = pd.DataFrame(rows); print(D.to_string())
open('m4_tme_tenor_etf.md', 'w').write("# tme instrument by tenor, equal-ish risk, next to core + auct (13 Dec 2026)\n\n" + D.to_markdown(index=False) + "\n")
