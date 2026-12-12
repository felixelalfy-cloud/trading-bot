"""M3 follow-up: (1) alpha vs QQQ (is it more than less beta?), (2) small-account cost model for IBKR:
fixed 1.25 EUR per trade (Xetra tiered minimum) on a 1,000 EUR account + 0.05% spread, and a rebalance band
for D (trade only if weight moves > band). Reuses m3_lowturnover.py data (/tmp/m3_px.pkl)."""
import numpy as np, pandas as pd, sys
src = open('m3_lowturnover.py').read().split("TRAIN, TEST =")[0]
exec(src)
from tabulate import tabulate
TRAIN, TEST = ('2005-01-01', '2015-12-31'), ('2016-01-01', '2026-12-11')
ACC, FIX, SPR = 1000.0, 1.25, 0.0005

def run_small(wm, band=0.0):
    w = wm.fillna(0).copy()
    if band > 0:                        # hold old weights unless the move is > band
        last = None; rows = []
        for d, row in w.iterrows():
            if last is None or (row - last).abs().max() > band: last = row
            rows.append(last)
        w = pd.DataFrame(rows, index=w.index)
    wd = w.reindex(C.index).ffill().shift(1).fillna(0)
    gross = (wd * R[wd.columns]).sum(axis=1)
    dw = wd.diff().abs().fillna(0)
    ntr = (dw > 1e-9).sum(axis=1)       # number of tickets that day
    cost = dw.sum(axis=1) * SPR + ntr * FIX / ACC
    return gross - cost, ntr

def alpha(r, per):
    r = r.loc[per[0]:per[1]]; q = R['QQQ'].loc[per[0]:per[1]]
    df = pd.concat([r, q], axis=1).dropna(); y, x = df.iloc[:, 0], df.iloc[:, 1]
    b = np.cov(y, x)[0, 1] / x.var(); a = y - b * x
    return round(b, 2), round(a.mean() * 252 * 100, 1), round(a.mean() / a.std() * np.sqrt(len(a)), 2)

out = []
cands = [('A QQQ>SMA6', var_A(6), 0), ('D volmanaged', var_D(), 0), ('D volmanaged band20%', var_D(), 0.2),
         ('B dualmom3', var_B(3), 0), ('C top2 3m', var_C(3), 0)]
for nm, wm, band in cands:
    r, ntr = run_small(wm, band)
    for per, lab in [(TRAIN, 'TRAIN'), (TEST, 'TEST')]:
        s = stats(r, nm, per); b, a, ta = alpha(r, per)
        yrs = (pd.Timestamp(per[1]) - pd.Timestamp(per[0])).days / 365.25
        out.append(dict(s, period=lab, tickets_yr=round(ntr.loc[per[0]:per[1]].sum() / yrs, 1), beta=b, alpha_pct=a, alpha_t=ta))
for per, lab in [(TRAIN, 'TRAIN'), (TEST, 'TEST')]:
    out.append(dict(stats(R['QQQ'], 'QQQ B&H', per), period=lab))
md = ['# M3 small-account check (1,000 EUR, 1.25 EUR/ticket + 0.05% spread)\n',
      'alpha = yearly return not explained by QQQ beta; alpha_t = its t-stat.\n', tabulate(out, headers='keys', tablefmt='pipe')]
open('m3_small_account.md', 'w').write('\n'.join(md) + '\n'); print('\n'.join(md))
