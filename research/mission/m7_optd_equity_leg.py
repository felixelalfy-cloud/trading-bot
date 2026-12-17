"""17 Dec 2026 (run M): option D equity leg choice. The live rule uses Nasdaq-100 (QQQ -> XNAS/LYMS), picked when tech had a great
decade. Same frozen rule (optd_shadow.run: 50% x min(1, 15%/21d vol), rotation TLT/GLD, 10-pt band, 1.40 EUR fees on 1k) with the
equity leg swapped: SPY (S&P 500 -> e.g. Xetra SXR8/CSPX), ACWI (MSCI All-World, 2008+), 50/50 QQQ+SPY. Pre-registered: switch
only if an alternative beats QQQ by Sharpe >= +0.05 in BOTH 2005-15 and 2016-26 (ACWI: 2009-15)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import numpy as np, pandas as pd, yfdl, optd_shadow as o
P = yfdl.close(["QQQ", "SPY", "ACWI", "TLT", "GLD", "SHY"], start="2003-01-01")
P["MIX"] = (P.QQQ.pct_change().fillna(0) * 0.5 + P.SPY.pct_change().fillna(0) * 0.5).add(1).cumprod()
def st(r):
    eq = (1 + r).cumprod(); y = len(r) / 252
    return dict(cagr=round((eq.iloc[-1] ** (1 / y) - 1) * 100, 1), sharpe=round(r.mean() / r.std() * np.sqrt(252), 2), dd=round((eq / eq.cummax() - 1).min() * 100, 1))
rows = []
for leg in ("QQQ", "SPY", "MIX", "ACWI"):
    px = P[[leg, "TLT", "GLD", "SHY"]].rename(columns={leg: "QQQ"}).dropna()
    r, W, _ = o.run(px, start=px.index[0])
    for per, a, b in (("2005-15", "2005", "2015"), ("2016-26", "2016", "2026"), ("2022", "2022", "2022")):
        x = r[a:b]
        if len(x) < 200: continue
        rows.append(dict(leg=leg, period=per, start=f"{x.index[0]:%Y-%m}", **st(x)))
t = pd.DataFrame(rows)
open(__file__.replace(".py", ".md"), "w").write("# Option D equity leg (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + t.to_markdown(index=False) + "\n")
print(t.to_string())
