"""Does a dip sleeve on SPY/IWM add to MRD QQQ/SMH/XLK? Live rule, 0.03%/side. Variants: (a) live 1/3 x 3; (b) 1/5 x 5 (same capital);
(c) live + SPY/IWM at 1/6 each on top (more gross). Next to 0.5 ROT too. Change only if (b) or (c) beats (a) by >= 0.05 Sharpe in both periods."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
S = ['QQQ','SMH','XLK','SPY','IWM','TLT','IAU']
px = yf.download(S, start='2003-01-01', auto_adjust=True, progress=False); C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); idx = C.index; COST = 0.0003
def leg(s):
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    pos = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
    return pos * R[s] - pos.diff().abs().fillna(0) * COST
LG = {s: leg(s) for s in ['QQQ','SMH','XLK','SPY','IWM']}
last = pd.Series(idx, index=idx).groupby(idx.to_period('M')).transform('max') == idx
mom = C[['TLT','IAU']] / C[['TLT','IAU']].shift(126) - 1; tgt = pd.DataFrame(np.nan, index=idx, columns=['TLT','IAU'])
for d in idx[last]:
    m = mom.loc[d].dropna(); m = m[m > 0]; row = {'TLT': 0.0, 'IAU': 0.0}
    if len(m): row[m.idxmax()] = 1.0
    tgt.loc[d] = pd.Series(row)
W = tgt.ffill().fillna(0).shift(1).fillna(0); rot = (W * R[['TLT','IAU']]).sum(axis=1) - W.diff().abs().sum(axis=1).fillna(0) * COST
a = sum(LG[s] for s in ['QQQ','SMH','XLK']) / 3
b = sum(LG[s] for s in LG) / 5
c = a + (LG['SPY'] + LG['IWM']) / 6
rows = []
for nm, x in [('(a) live 1/3 x QQQ/SMH/XLK', a), ('(b) 1/5 x 5 ETFs', b), ('(c) live + SPY/IWM 1/6 each', c),
              ('(a) + 0.5 ROT', a + .5*rot), ('(b) + 0.5 ROT', b + .5*rot), ('(c) + 0.5 ROT', c + .5*rot), ('corr SPY/IWM dip vs live', None)]:
    if x is None:
        z = (LG['SPY'] + LG['IWM']) / 2
        rows.append(dict(name=nm, **{p: round(z.loc[s:e].corr(a.loc[s:e]), 2) for p, s, e in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]})); continue
    row = dict(name=nm)
    for p, s, e in [('06-15', '2006', '2015'), ('16-26', '2016', '2026')]:
        st = stats(x.loc[s:e]); row[p] = st['sharpe']; row[f'cagr {p}'] = st['cagr']; row[f'dd {p}'] = st['maxdd']
    rows.append(row)
md = ["# Dip sleeve on SPY/IWM next to MRD (live rule, 0.03%/side)\n", pd.DataFrame(rows).to_markdown(index=False)]
open('m3_mrd_spyiwm.md', 'w').write("\n".join(md)); print("\n".join(md))
