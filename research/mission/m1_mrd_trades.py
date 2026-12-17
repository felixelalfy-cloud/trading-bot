"""MRD per trade 2006-2026 (17 Dec 2026, run I): live rule (tools/core_shadow.py), each leg 1/3; a trade = one holding spell of one leg
(entry close -> exit close), after 0.03%/side. Mean, median, hit rate, avg hold, trades per year -> what a normal month of paper
trades looks like (for the forward scorecard)."""
import os, sys, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs
H = os.path.dirname(os.path.abspath(__file__))
px = yf.download(cs.MRD, start='2005-01-01', end='2026-12-17', auto_adjust=True, progress=False)
C, Hh, L = px['Close'], px['High'], px['Low']
w = cs.weights(C.assign(TLT=C.QQQ, IAU=C.QQQ), Hh.assign(TLT=Hh.QQQ, IAU=Hh.QQQ), L.assign(TLT=L.QQQ, IAU=L.QQQ), start='2006-01-03')[cs.MRD]
rows = []
for s in cs.MRD:
    on = (w[s] > 0).astype(int); start = None
    for i in range(len(on)):
        d = on.index[i]
        if on.iloc[i] and start is None: start = i
        if start is not None and (not on.iloc[i] or i == len(on) - 1):
            if not on.iloc[i]:
                e, x = on.index[start], d
                rows.append(dict(sym=s, entry=e, year=e.year, days=i - start, ret=(C[s][x] / C[s][e] - 1) * 100 - 0.06))
            start = None
T = pd.DataFrame(rows)
out = ['# MRD per trade 2006-2026 (17 Dec 2026, run I)\n', __doc__, '']
for a, b in [(2006, 2015), (2016, 2021), (2022, 2026)]:
    x = T[(T.year >= a) & (T.year <= b)]
    out.append(f'- {a}-{b}: {len(x)} trades ({len(x) / (b - a + 1):.0f}/yr, all legs), mean {x.ret.mean():+.2f}%, median {x.ret.median():+.2f}%, hit {(x.ret > 0).mean():.0%}, '
               f'avg win {x.ret[x.ret > 0].mean():+.2f}% / avg loss {x.ret[x.ret <= 0].mean():+.2f}%, avg hold {x.days.mean():.1f} days, worst {x.ret.min():+.1f}%')
mth = T[(T.year >= 2016) & (T.entry < '2026-12-01')].groupby(T.entry.dt.to_period('M')).size()
out.append(f'- trades per month 2016-26: median {mth.median():.0f}, months with 0 trades {(len(pd.period_range("2016-01", "2026-11", freq="M")) - len(mth))} of 131')
txt = '\n'.join(out); print(txt); open(os.path.join(H, 'm1_mrd_trades.md'), 'w').write(txt + '\n')
