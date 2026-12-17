"""tme sleeve: long bond (VGLT/TLT 0.5, live) vs intermediate (IEF 1.0, ~same duration dollars) vs split (17 Dec 2026, run H).
Reason to look (H11): month-end effect stronger in t on mid-curve lately. Sleeve returns in % of account per year, Sharpe of the
sleeve, and Sharpe of core (MRD + 0.5 ROT) + sleeve. Cost 0.03%/side. TLT stands in for VGLT before 2010.
Rule: switch only if better in BOTH 2003-14 and 2015-26 by Sharpe of core+sleeve >= +0.03, and gross use is not higher."""
import sys, os, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs
HERE = os.path.dirname(os.path.abspath(__file__))
px = yf.download(cs.MRD + cs.ROT + ['VGLT', 'IEF'], start='2002-08-01', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']
w = cs.weights(C[cs.MRD + cs.ROT].dropna(), H[cs.MRD + cs.ROT].dropna(), L[cs.MRD + cs.ROT].dropna(), start='2003-01-02')
R = C.pct_change()
core = ((w.shift(1) * R[w.columns]).sum(axis=1) - w.diff().abs().sum(axis=1) * cs.COST).loc['2003':'2026-11-30']
long_r = R['VGLT'].where(R.index >= '2010-01-01', R['TLT']).fillna(R['TLT'])
idx = core.index; ym = idx.to_period('M'); pos = pd.Series(idx, index=idx).groupby(ym).cumcount(ascending=False)
inwin = (pos <= 2).astype(float)                       # held on the last 3 trading days (return of those days)
def sleeve(wl, wi):
    hold = inwin * 1.0
    gross = wl + wi
    r = hold * (wl * long_r.reindex(idx) + wi * R['IEF'].reindex(idx)).fillna(0)
    ch = hold.diff().abs().fillna(0) * gross * cs.COST
    return r - ch
V = {'live VGLT 0.5': sleeve(0.5, 0), 'IEF 1.0': sleeve(0, 1.0), 'split VGLT 0.25 + IEF 0.5': sleeve(0.25, 0.5), 'IEF 0.5': sleeve(0, 0.5)}
sh = lambda x: x.mean() / x.std() * np.sqrt(252)
out = ['# tme sleeve: VGLT vs IEF (17 Dec 2026, run H)\n', 'Sleeve return %/yr (of account) | sleeve Sharpe (all days) | Sharpe core+sleeve | gross in window\n',
       '| variant | 2003-14 %/yr | 2003-14 core+ Sharpe | 2015-26 %/yr | 2015-26 core+ Sharpe | 2022-26 %/yr | gross |', '|---|---|---|---|---|---|---|']
base = {}
for k, s in V.items():
    cells = []
    for lo, hi in [('2003', '2014'), ('2015', '2026'), ('2022', '2026')]:
        a = s.loc[lo:hi]; cc = core.loc[lo:hi]
        cells.append((a.sum() / (len(a) / 252) * 100, sh(cc + a)))
    out.append(f'| {k} | {cells[0][0]:+.2f} | {cells[0][1]:.3f} | {cells[1][0]:+.2f} | {cells[1][1]:.3f} | {cells[2][0]:+.2f} | {"1.0" if "IEF 1.0" in k else ("0.75" if "split" in k else "0.5")} |')
out.append(f'\ncore alone Sharpe: 2003-14 {sh(core.loc["2003":"2014"]):.3f}, 2015-26 {sh(core.loc["2015":"2026"]):.3f}')
open(os.path.join(HERE, 'm3_tme_ief.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
