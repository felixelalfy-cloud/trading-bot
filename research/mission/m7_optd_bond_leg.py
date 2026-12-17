"""17 Dec 2026 (run M): option D bond candidate in the rotation: TLT (20y+, live -> IS04) vs IEF (7-10y, e.g. Xetra IBTM/CBU0) vs
TLH (10-20y). Same frozen rule (optd_shadow.run). Pre-registered: switch only if Sharpe >= +0.05 better in BOTH 2005-15 and 2016-26."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import numpy as np, pandas as pd, yfdl, optd_shadow as o
P = yfdl.close(["QQQ", "TLT", "IEF", "TLH", "GLD", "SHY"], start="2003-01-01")
def st(r):
    eq = (1 + r).cumprod(); y = len(r) / 252
    return dict(cagr=round((eq.iloc[-1] ** (1 / y) - 1) * 100, 1), sharpe=round(r.mean() / r.std() * np.sqrt(252), 2), dd=round((eq / eq.cummax() - 1).min() * 100, 1))
rows = []
for leg in ("TLT", "IEF", "TLH"):
    px = P[["QQQ", leg, "GLD", "SHY"]].rename(columns={leg: "TLT"}).dropna()
    r, W, _ = o.run(px, start=px.index[0])
    for per, a, b in (("2005-15", "2005", "2015"), ("2016-26", "2016", "2026"), ("2022", "2022", "2022")):
        x = r[a:b]
        if len(x) > 200: rows.append(dict(bond=leg, period=per, start=f"{x.index[0]:%Y-%m}", **st(x)))
t = pd.DataFrame(rows)
open(__file__.replace(".py", ".md"), "w").write("# Option D bond leg (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + t.to_markdown(index=False) + "\n")
print(t.to_string())
