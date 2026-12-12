"""MRD with a VIX filter (fixed in advance, 2 variants): (1) skip new entries when VIX > VIX3M (backwardation = panic),
(2) skip when VIX > 30. Keep only if Sharpe improves by >= 0.05 in BOTH 2007-15 and 2016-26 (VIX3M starts 2007)."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ','SMH','XLK','^VIX','^VIX3M'], start='2006-06-01', auto_adjust=True, progress=False)
C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change(); COST = 0.0003
vix, v3 = C['^VIX'].ffill(), C['^VIX3M'].ffill()
def run(block):
    legs = []
    for s in ['QQQ','SMH','XLK']:
        c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
        sig = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean())))
        if block is not None: sig = sig & ~block
        pos = sig.astype(float).shift(1).fillna(0)
        legs.append(pos * R[s] - pos.diff().abs().fillna(0) * COST)
    return pd.concat(legs, axis=1).mean(axis=1)
rows = []
for nm, b in [('live (no filter)', None), ('skip when VIX > VIX3M', vix > v3), ('skip when VIX > 30', vix > 30)]:
    r = run(b); row = dict(name=nm)
    for per, a, e in [('07-15', '2007', '2015'), ('16-26', '2016', '2026')]:
        s = stats(r.loc[a:e]); row[f'sharpe {per}'] = s['sharpe']; row[f'cagr {per}'] = s['cagr']; row[f'dd {per}'] = s['maxdd']
    rows.append(row)
D = pd.DataFrame(rows)
md = ["# MRD with VIX filters (rule fixed in advance)\n", D.to_markdown(index=False), f"\nDays VIX > VIX3M: {(vix > v3).loc['2007':].mean()*100:.0f}%; VIX > 30: {(vix > 30).loc['2007':].mean()*100:.0f}%"]
open('m3_mrd_vix.md', 'w').write("\n".join(md)); print("\n".join(md))
