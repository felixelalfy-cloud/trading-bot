"""13 Dec 2026 (worker): tme trend tilt. m3_tme_regime2: the month-end yield drop is ~2x larger when yields FELL over the prior
63 days (both eras, both tenors). Tradable version: at entry (close of the 4th-last day) look at TLT's 63-day return
(bond price up = yields down). Weights fixed in advance: falling-yield regime 0.75, rising 0.25 (same average as the live 0.5).
Compare next to core (MRD + 0.5 ROT) + auct, 2006-15 / 2016-26. Keep only if Sharpe +0.05 in BOTH and DD not worse by > 1 pp.
TLT used as VGLT stand-in (corr 0.98) to reach 2006."""
import sys, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, '../../tools'); import core_shadow as cs
from lib import stats
px = yf.download(cs.MRD + cs.ROT, start='2004-01-01', end='2026-12-12', auto_adjust=True, progress=False)
core, _ = cs.run(px['Close'], px['High'], px['Low'], start='2005-07-01')
C = px['Close']
auct = cs.auct_run(C[['TLT']].rename(columns={'TLT': 'SPTL'}), start='2005-07-01', dates=pd.read_csv('auction_dates_30y.csv').date.tolist()).reindex(core.index).fillna(0)
t = C['TLT'].dropna(); idx = t.index; ym = idx.to_period('M')
rank = pd.Series(1, index=idx).groupby(ym).cumsum(); cnt = pd.Series(1, index=idx).groupby(ym).transform('sum')
win = ((cnt - rank) < 3)
entry = ((cnt - rank) == 3)                          # 4th-last day close = entry
mom = t / t.shift(63) - 1
wt_entry = pd.Series(np.nan, idx); wt_entry[entry] = np.where(mom[entry] > 0, 0.75, 0.25)
wt = wt_entry.ffill().where(win, 0.0).fillna(0)      # weight held over the 3 window return days
r = t.pct_change().fillna(0)
def sleeve(w):
    w = pd.Series(w, idx) if np.isscalar(w) else w
    w = w.where(win, 0.0)
    return (w * r - w.diff().abs().fillna(0) * cs.COST).reindex(core.index).fillna(0)
flat, tilt = sleeve(0.5), sleeve(wt)
rows = []
for per, a, b in [('2006-15', '2006', '2015'), ('2016-26', '2016', '2026'), ('2020-26', '2020', '2026')]:
    for name, s in [('flat 0.5 (live)', flat), ('trend tilt 0.75/0.25', tilt)]:
        st = stats((core + auct + s).loc[a:b]); al = stats(s.loc[a:b])
        rows.append(dict(period=per, tme=name, engine_sharpe=st['sharpe'], engine_dd=st['maxdd'], engine_cagr=st['cagr'], sleeve_sharpe=al['sharpe'],
                         sleeve_pct_yr=round(s.loc[a:b].sum() / (len(s.loc[a:b]) / 252) * 100, 2)))
D = pd.DataFrame(rows); print(D.to_string())
print('share of months in falling-yield regime:', round((mom[entry] > 0).mean(), 2))
open('m4_tme_trend_tilt.md', 'w').write("# tme trend tilt next to core + auct (13 Dec 2026)\n\n" + D.to_markdown(index=False) +
  f"\n\nFalling-yield (TLT 63d up) share of entries: {(mom[entry] > 0).mean():.2f}\n")
