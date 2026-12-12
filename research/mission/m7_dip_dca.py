"""12 Dec 2026 (mission M7): free improvement for Felix's real-money savings buys at IBKR?
Each month one buy of QQQ (stand-in for LYMS). Fixed = first trading day of the month (or of the 2-month block).
Dip-timed = first day in the block whose close has IBS < 0.3 (or RSI2 < 20); if none, the last day of the block.
Same number of orders -> same fees. Measure: average price paid vs the fixed-day price (bp), per period, t-stat.
Caveat: Felix buys on Xetra during EU hours; this uses US closes (signal known at 15:50 NY = 21:50 Berlin, after Xetra closes
-> on Xetra he would buy the NEXT morning). So also test 'buy next day's open' after the signal."""
import os, numpy as np, pandas as pd, yfinance as yf
from lib import rsi2
px = yf.download("QQQ", start="1999-03-01", end="2026-12-12", auto_adjust=True, progress=False)
C, H, L, O = [px[k].squeeze() for k in ["Close", "High", "Low", "Open"]]
ibs = (C - L) / (H - L).replace(0, np.nan); r2 = rsi2(C)
sig = (ibs < 0.3) | (r2 < 20)
rows = []
for block in [1, 2, 3]:
    per = (C.index.year * 12 + C.index.month - 1) // block
    res = []
    for k, g in C.groupby(per):
        d = g.index; s = sig.reindex(d)
        hit = d[s.values]
        fixed = g.iloc[0]
        if len(hit):
            dd = hit[0]; close_px = C[dd]
            nxt = C.index[C.index.get_loc(dd) + 1] if C.index.get_loc(dd) + 1 < len(C) else None
            open_px = O[nxt] if nxt is not None else close_px
        else:
            close_px = g.iloc[-1]; open_px = g.iloc[-1]
        # value at end of the block per unit invested -> compare shares bought per euro
        res.append(dict(year=d[0].year, close_gain=fixed / close_px - 1, open_gain=fixed / open_px - 1))
    R = pd.DataFrame(res)
    for a, b in [(1999, 2004), (2005, 2015), (2016, 2026)]:
        x = R[(R.year >= a) & (R.year <= b)]
        for col in ["close_gain", "open_gain"]:
            v = x[col]
            rows.append(dict(block_months=block, period=f"{a}-{b}", exec=col.split("_")[0], n=len(v),
                             mean_bp=round(v.mean() * 1e4, 1), median_bp=round(v.median() * 1e4, 1),
                             t=round(v.mean() / v.std() * np.sqrt(len(v)), 2), win_pct=round((v > 0).mean() * 100)))
T = pd.DataFrame(rows)
out = ["# Dip-timed savings buys vs fixed day (12 Dec 2026, worker)", "",
       "Gain = extra shares per euro vs buying on the first trading day of the block (positive = cheaper). 'open' = buy at the next day's open after the US-close signal (what Felix can do on Xetra).", "",
       T.to_markdown(index=False), ""]
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "m7_dip_dca.md"), "w").write("\n".join(out)); print("\n".join(out))
