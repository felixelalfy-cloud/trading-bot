"""12 Dec 2026 (worker): MRD with a volume filter (fixed in advance): (1) only dips on HIGH volume (day volume > 20d avg),
(2) only dips on LOW volume (<= 20d avg), (3) size 1.5x on high-volume dips, 0.5x on low. Keep only if Sharpe improves
by >= 0.05 in BOTH 2005-15 and 2016-26 (2000-04 shown too). Live caveat: at 15:50 only ~90% of the day's volume is known."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats
px = yf.download(['QQQ', 'SMH', 'XLK'], start='1999-06-01', end='2026-12-12', auto_adjust=True, progress=False)
C, H, L, V = px['Close'], px['High'], px['Low'], px['Volume']; R = C.pct_change(); COST = 0.0003
def run(mode):
    legs = []
    for s in ['QQQ', 'SMH', 'XLK']:
        c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
        sig = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float)
        hv = (V[s] > V[s].rolling(20).mean().shift(1)).astype(float)
        if mode == 'high': sig = sig * hv
        elif mode == 'low': sig = sig * (1 - hv)
        elif mode == 'size': sig = sig * (0.5 + hv)
        pos = sig.shift(1).fillna(0)
        legs.append(pos * R[s] - pos.diff().abs().fillna(0) * COST)
    return pd.concat(legs, axis=1).mean(axis=1)
rows = []
for nm in ['live', 'high', 'low', 'size']:
    r = run(nm); row = dict(variant=nm)
    for a, e in [('2000', '2004'), ('2005', '2015'), ('2016', '2026')]:
        s = stats(r.loc[a:e]); row[f'sh {a[2:]}-{e[2:]}'] = s['sharpe']; row[f'cagr {a[2:]}-{e[2:]}'] = s['cagr']; row[f'dd {a[2:]}-{e[2:]}'] = s['maxdd']
    rows.append(row)
D = pd.DataFrame(rows)
md = ["# MRD with volume filters (rule fixed in advance; 12 Dec 2026, worker)\n", D.to_markdown(index=False)]
open('m3_mrd_volume.md', 'w').write("\n".join(md)); print("\n".join(md))
