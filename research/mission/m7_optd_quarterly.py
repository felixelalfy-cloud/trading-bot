"""IBKR option D at 1,000 EUR: re-decide QUARTERLY instead of monthly, and wider trade bands (17 Dec 2026, run H).
G22 showed weekly/2-weekly are worse (fees). Does going the other way (fewer tickets) help? Live: monthly, band 10 pts.
Same costs as tools/optd_shadow.py (1.40 EUR/ticket, 0.05% spread). Periods 2006-15 / 2016-26."""
import sys, os, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import optd_shadow as od
HERE = os.path.dirname(os.path.abspath(__file__))
px = yf.download(["QQQ", "TLT", "GLD", "SHY"], start="2005-01-01", auto_adjust=True, progress=False)["Close"].dropna()
orig = od.weights

def quarterly(p):
    W = orig(p); return W[[d.month in (3, 6, 9, 12) for d in W.index]]

def stats(r):
    eq = (1 + r).cumprod(); y = len(r) / 252
    return eq.iloc[-1] ** (1 / y) - 1, r.mean() / r.std() * np.sqrt(252), (eq / eq.cummax() - 1).min()

out = ['# Option D: monthly vs quarterly, trade band 10/15/20 pts (17 Dec 2026, run H)\n', '1,000 EUR, 1.40 EUR per ticket. CAGR / Sharpe / max DD.\n',
       '| variant | 2006-15 | 2016-26 | tickets/yr |', '|---|---|---|---|']
for freq in ['monthly', 'quarterly']:
    for band in [0.10, 0.15, 0.20]:
        od.weights = orig if freq == 'monthly' else quarterly
        r, W, q = od.run(px, start='2006-01-03', band=band)
        od.weights = orig
        tk = (W.diff().abs().sum(axis=1) > 1e-9).sum() / (len(W) / 252)
        cells = []
        for lo, hi in [('2006', '2015'), ('2016', '2026')]:
            c, s, d = stats(r.loc[lo:hi]); cells.append(f'{c*100:.1f}% / {s:.2f} / {d*100:.0f}%')
        out.append(f'| {freq} band {int(band*100)} | {cells[0]} | {cells[1]} | ~{tk:.1f} rebalance days |')
open(os.path.join(HERE, 'm7_optd_quarterly.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
