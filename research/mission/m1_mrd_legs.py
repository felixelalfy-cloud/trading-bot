"""MRD per leg (QQQ / SMH / XLK) by year, 2006-2026 (17 Dec 2026, run H): is the book carried by one leg (chip stocks) lately?
Live rule from tools/core_shadow.py, each leg 1/3, cost 0.03%/side. Contribution in % of the account per year + leg Sharpe."""
import os, sys, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs
HERE = os.path.dirname(os.path.abspath(__file__))
px = yf.download(cs.MRD, start='2005-01-01', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']
w = cs.weights(C.assign(TLT=C.QQQ, IAU=C.QQQ), H.assign(TLT=H.QQQ, IAU=H.QQQ), L.assign(TLT=L.QQQ, IAU=L.QQQ), start='2006-01-03')[cs.MRD]
R = C.pct_change().shift(-1)
leg = (w * R - w.diff().abs() * cs.COST).dropna()
out = ['# MRD per leg by year (17 Dec 2026, run H)\n', 'Contribution % of account (each leg max 1/3).\n', '| year | QQQ | SMH | XLK | total | corr SMH vs QQQ leg |', '|---|---|---|---|---|---|']
for y, g in leg.groupby(leg.index.year):
    c = g.sum() * 100
    out.append(f'| {y} | {c.QQQ:+.1f} | {c.SMH:+.1f} | {c.XLK:+.1f} | {c.sum():+.1f} | {g.SMH.corr(g.QQQ):+.2f} |')
sh = lambda x: x.mean() / x.std() * np.sqrt(252)
for lo, hi in [('2006', '2015'), ('2016', '2022'), ('2023', '2026')]:
    g = leg.loc[lo:hi]; out.append(f'- {lo}-{hi} leg Sharpe QQQ {sh(g.QQQ):.2f}, SMH {sh(g.SMH):.2f}, XLK {sh(g.XLK):.2f}; book {sh(g.sum(axis=1)):.2f}; share of P&L SMH {g.SMH.sum()/g.sum().sum()*100:.0f}%')
open(os.path.join(HERE, 'm1_mrd_legs.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out[-3:])); print('\n'.join(out[-24:-3]))
