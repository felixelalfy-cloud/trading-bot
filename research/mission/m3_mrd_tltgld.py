"""MRD live rule (IBS<0.3 OR (RSI2<20 & close>SMA200)), held while on, 0.03%/side, on TLT, IEF, GLD, IAU, plus DIA/EFA/EEM.
Rule fixed (no tuning). Is the dip effect present outside US tech, and does it add to the engine?"""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats, alpha
S = ['TLT', 'IEF', 'GLD', 'IAU', 'DIA', 'EFA', 'EEM', 'QQQ']
px = yf.download(S, start='2003-01-01', auto_adjust=True, progress=False); C, H, L = px['Close'], px['High'], px['Low']; R = C.pct_change()
def leg(s, cost=0.0003):
    c = C[s]; ibs = (c - L[s]) / (H[s] - L[s]).replace(0, np.nan)
    pos = ((ibs < 0.3) | ((rsi2(c) < 20) & (c > c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
    return pos * R[s] - pos.diff().abs().fillna(0) * cost, pos
rows = []
for s in S:
    r, pos = leg(s)
    for per, a, b in [('2005-15', '2005', '2015'), ('2016-26', '2016', '2026')]:
        x = r.loc[a:b]; bh = R[s].loc[a:b]
        rows.append(dict(sym=s, period=per, **stats(x), expo=round(pos.loc[a:b].mean(), 2), bh_sharpe=stats(bh)['sharpe'],
                         **{f'vs_own_{k}': v for k, v in alpha(x, bh).items()}))
md = ["# MRD live rule on bonds, gold and non-tech equity ETFs (0.03%/side)\n", "vs_own_* = regression on the ETF's own buy & hold returns.\n",
      pd.DataFrame(rows).to_markdown(index=False)]
open('m3_mrd_tltgld.md', 'w').write("\n".join(md)); print("\n".join(md))
