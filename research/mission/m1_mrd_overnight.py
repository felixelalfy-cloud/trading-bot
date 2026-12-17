"""MRD: how much of the profit comes overnight (close -> next open) vs next day (open -> close)? (17 Dec 2026, run I)
If the dip bounce is mostly overnight, an 'exit at next open' variant (market-on-open, re-enter at 15:50 if the signal is still on)
could keep the profit with less day risk. Live rule from tools/core_shadow.py (each leg 1/3), cost 0.03%/side, open-exit variant pays
the round trip every held day. Periods 2006-15 (unseen) / 2016-26. Pass for a change = Sharpe +0.05 in both."""
import os, sys, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs
HERE = os.path.dirname(os.path.abspath(__file__))
px = yf.download(cs.MRD, start='2005-01-01', end='2026-12-17', auto_adjust=True, progress=False)
C, H, L, O = px['Close'], px['High'], px['Low'], px['Open']
w = cs.weights(C.assign(TLT=C.QQQ, IAU=C.QQQ), H.assign(TLT=H.QQQ, IAU=H.QQQ), L.assign(TLT=L.QQQ, IAU=L.QQQ), start='2006-01-03')[cs.MRD]
on = (O.shift(-1) / C - 1)            # close t -> open t+1
idy = (C.shift(-1) / O.shift(-1) - 1)  # open t+1 -> close t+1
full = C.pct_change().shift(-1)
live = (w * full - w.diff().abs() * cs.COST).sum(axis=1)
onl = (w * on).sum(axis=1); idl = (w * idy).sum(axis=1)
openx = (w * on - w * 2 * cs.COST).sum(axis=1)   # every held night: buy at close, sell at next open
sh = lambda x: x.mean() / x.std() * np.sqrt(252)
rows = []
for a, b in [('2006', '2015'), ('2016', '2026'), ('2023', '2026')]:
    rows.append(dict(period=f'{a}-{b}', live_sharpe=round(sh(live.loc[a:b]), 2), live_pct_yr=round(live.loc[a:b].mean() * 25200, 1),
                     overnight_part_pct_yr=round(onl.loc[a:b].mean() * 25200, 1), day_part_pct_yr=round(idl.loc[a:b].mean() * 25200, 1),
                     open_exit_sharpe=round(sh(openx.loc[a:b]), 2), open_exit_pct_yr=round(openx.loc[a:b].mean() * 25200, 1)))
T = pd.DataFrame(rows); o = T.to_markdown(index=False); print(o)
open(os.path.join(HERE, 'm1_mrd_overnight.md'), 'w').write('# MRD overnight vs next-day split (17 Dec 2026, run I)\n\n' + __doc__ + '\n\n' + o + '\n')
