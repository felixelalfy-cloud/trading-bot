"""ROT (TLT/IAU 6-month momentum, monthly, live on paper at 0.5 weight) per year and its correlation with the MRD book (17 Dec 2026, run H).
Question: is ROT still doing its job (diversifier: positive return, low/negative correlation to MRD) in 2023-26?"""
import sys, os, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs
HERE = os.path.dirname(os.path.abspath(__file__))
px = yf.download(cs.MRD + cs.ROT, start='2005-01-01', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']
w = cs.weights(C, H, L, start='2006-03-01')
R = C.pct_change().shift(-1).reindex(w.index)
def book(cols):
    ww = w[cols]; return ((ww * R[cols]).sum(axis=1) - ww.diff().abs().sum(axis=1) * cs.COST).dropna()
rot, mrd = book(cs.ROT), book(cs.MRD)
out = ['# ROT per year and vs MRD (17 Dec 2026, run H)\n', 'Live weights from tools/core_shadow.py (ROT at its live 0.5 weight). Returns in % of the account.\n',
       '| year | ROT % | ROT Sharpe | MRD % | corr(ROT, MRD) daily | MRD+ROT Sharpe | MRD alone Sharpe | held (days TLT/IAU/cash) |', '|---|---|---|---|---|---|---|---|']
sh = lambda x: x.mean() / x.std() * np.sqrt(252) if x.std() > 0 else np.nan
for y in range(2006, 2027):
    a, b = rot[str(y)], mrd[str(y)]
    ww = w.loc[str(y)]
    held = f"{(ww['TLT']>0).sum()}/{(ww['IAU']>0).sum()}/{((ww['TLT']==0)&(ww['IAU']==0)).sum()}"
    out.append(f"| {y} | {((1+a).prod()-1)*100:+.1f} | {sh(a):.2f} | {((1+b).prod()-1)*100:+.1f} | {a.corr(b):+.2f} | {sh(a+b):.2f} | {sh(b):.2f} | {held} |")
for lo, hi in [('2006', '2015'), ('2016', '2022'), ('2023', '2026')]:
    a, b = rot[lo:hi], mrd[lo:hi]
    out.append(f"- {lo}-{hi}: ROT Sharpe {sh(a):.2f}, corr {a.corr(b):+.2f}, MRD alone {sh(b):.2f} -> MRD+ROT {sh(a+b):.2f}")
open(os.path.join(HERE, 'm3_rot_recent.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
