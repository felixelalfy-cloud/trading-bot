"""17 Dec 2026 (run K): ROT 'timing luck' (paper sleeve: 0.5 x better of TLT/IAU by 126d return if > 0, else cash; decided at the
month-end close). Same rule decided k trading days earlier/later (k = -10..+10), 0.03%/side, cash = 0. Periods 2006-15 / 2016-26."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "..", "tools"))
import numpy as np, pandas as pd, yfdl
px = yfdl.close(["TLT", "IAU"], start="2004-06-01").dropna()
idx = px.index; R = px.pct_change().fillna(0); mom = px / px.shift(126) - 1
pos = pd.Series(np.arange(len(idx)), index=idx); me = pos.groupby(idx.to_period("M")).max().values
out = []
for k in range(-10, 11, 2):
    rows = {}
    for i in me:
        if not 0 <= i + k < len(idx): continue
        d = idx[i + k]; m = mom.loc[d].dropna(); m = m[m > 0]
        w = pd.Series(0.0, index=px.columns)
        if len(m): w[m.idxmax()] = 0.5
        rows[d] = w
    W = pd.DataFrame(rows).T.reindex(idx).ffill().fillna(0)
    r = (W.shift(1).fillna(0) * R).sum(axis=1) - W.diff().abs().sum(axis=1).fillna(0) * 0.0003
    for per, a, b in (("2006-15", "2006", "2015"), ("2016-26", "2016", "2026")):
        x = r[a:b]; eq = (1 + x).cumprod()
        out.append(dict(k=k, period=per, cagr=round((eq.iloc[-1] ** (252 / len(x)) - 1) * 100, 1), sharpe=round(x.mean() / x.std() * np.sqrt(252), 2)))
pv = pd.DataFrame(out).pivot(index="k", columns="period", values=["sharpe", "cagr"])
with open(os.path.join(H, "m3_rot_offset.md"), "w") as f:
    f.write("# ROT timing luck (17 Dec 2026, run K)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + pv.to_markdown() + "\n")
print(pv.to_string())
