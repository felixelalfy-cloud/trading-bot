"""M7 prep: at which IBKR account size does MRD (+ROT) survive real costs? IBKR Tiered Xetra: 0.05% commission, min 1.25 EUR,
+ ~0.10 EUR exchange/clearing, + half-spread of a UCITS Nasdaq-100 ETF (~0.02-0.04%). MRD = 3 slots (1/3 each), ROT 0.5.
Cost per side = max(1.35 EUR, 0.05% x order) / order + half-spread. Unseen 2006-15 and 2016-26."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK','TLT','IAU'], start='2003-01-01', auto_adjust=True, progress=False); C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); idx = C.index
P = {}
for s in ['QQQ','SMH','XLK']:
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    P[s] = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
last = pd.Series(idx, index=idx).groupby(idx.to_period('M')).transform('max') == idx
mom = C[['TLT','IAU']] / C[['TLT','IAU']].shift(126) - 1; tgt = pd.DataFrame(np.nan, index=idx, columns=['TLT','IAU'])
for d in idx[last]:
    m = mom.loc[d].dropna(); m = m[m > 0]; row = {'TLT': 0.0, 'IAU': 0.0}
    if len(m): row[m.idxmax()] = 1.0
    tgt.loc[d] = pd.Series(row)
W = tgt.ffill().fillna(0).shift(1).fillna(0)
rows = []
for acct in (1000, 3000, 5000, 10000, 25000, 50000):
    for hs in (0.0002, 0.0004):
        def cside(w): return max(1.35, 0.0005 * acct * w) / (acct * w) + hs
        cm = cside(1 / 3); cr = cside(0.5)
        mrd = sum(P[s] * R[s] - P[s].diff().abs().fillna(0) * cm for s in P) / 3
        rot = (W * R[['TLT','IAU']]).sum(axis=1) - W.diff().abs().sum(axis=1).fillna(0) * cr
        for nm, x in [('MRD', mrd), ('MRD + 0.5 ROT', mrd + 0.5 * rot)]:
            row = dict(account_eur=acct, half_spread_pct=hs * 100, cost_side_mrd_pct=round(cm * 100, 3), name=nm)
            for per, a, b in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]:
                s_ = stats(x.loc[a:b]); row[f'sharpe {per}'] = s_['sharpe']; row[f'cagr {per}'] = s_['cagr']
            rows.append(row)
D = pd.DataFrame(rows)
md = ["# M7: MRD (+ROT) after IBKR small-account costs by account size\n", D.to_markdown(index=False),
      "\nQQQ buy & hold: Sharpe 0.62 / 0.85, CAGR 11.7 / 18.1 (06-15 / 16-26). Also: EUR/USD and UCITS tracking ignored."]
open('m7_cost_size.md', 'w').write("\n".join(md)); print("\n".join(md))
