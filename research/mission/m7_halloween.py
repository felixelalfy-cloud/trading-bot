"""12 Dec 2026 (mission M7/M3): 'Sell in May' / Halloween for the small IBKR account (2 orders/yr fits the fee structure).
Hold SPY/QQQ Nov-Apr, T-bills (BIL proxy: ^IRX) May-Oct. Cost 0.14%/order (IBKR ~1.40 EUR on ~1,000 EUR).
Periods: 1994-2004 / 2005-15 / 2016-26. Compare to buy & hold. Also: diff of monthly mean (winter - summer) t-stat."""
import os, numpy as np, pandas as pd, yfinance as yf
from lib import stats
px = yf.download(["SPY", "QQQ", "^IRX"], start="1993-01-01", end="2026-12-12", auto_adjust=True, progress=False)["Close"]
rf = (px["^IRX"].ffill() / 100 / 252).shift(1).fillna(0)
COST = 0.0014; out = ["# Halloween / Sell in May (12 Dec 2026, worker)", "", "Winter = Nov-Apr in the index, summer = T-bills. 0.14%/order.", ""]
rows = []
for sym in ["SPY", "QQQ"]:
    r = px[sym].pct_change()
    m = r.index.month; win = pd.Series(((m >= 11) | (m <= 4)).astype(float), index=r.index)
    pos = win.shift(1).fillna(0)                      # decided at the prior close
    strat = pos * r + (1 - pos) * rf - pos.diff().abs().fillna(0) * COST
    for a, b in [("1994", "2004"), ("2005", "2015"), ("2016", "2026")]:
        if sym == "QQQ" and a == "1994": a = "1999-04"
        s = stats(strat[a:b]); h = stats(r[a:b])
        mo = (1 + r[a:b]).resample("ME").prod() - 1
        w = mo[(mo.index.month >= 11) | (mo.index.month <= 4)]; su = mo[(mo.index.month >= 5) & (mo.index.month <= 10)]
        t = (w.mean() - su.mean()) / np.sqrt(w.var() / len(w) + su.var() / len(su))
        rows.append(dict(sym=sym, period=f"{a[:4]}-{b}", hal_cagr=s["cagr"], hal_sharpe=s["sharpe"], hal_dd=s["maxdd"],
                         hold_cagr=h["cagr"], hold_sharpe=h["sharpe"], hold_dd=h["maxdd"],
                         winter_mo=round(w.mean() * 100, 2), summer_mo=round(su.mean() * 100, 2), diff_t=round(t, 2)))
T = pd.DataFrame(rows); out += [T.to_markdown(index=False), ""]
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "m7_halloween.md"), "w").write("\n".join(out)); print("\n".join(out))
