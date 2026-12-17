"""17 Dec 2026 (run K): quarterly 'quad witching' (3rd Friday of Mar/Jun/Sep/Dec) - folklore says the FOLLOWING week is weak.
Tests fixed in advance on SPY/QQQ/IWM: (a) week after (Fri close -> next Fri close), (b) witching week (prior Fri close -> witching
Fri close), vs all other weeks. Halves 2000-12 / 2013-26. Pass = same sign, |t| >= 2 in both halves (Welch t vs other weeks).
Context: 18 Dec 2026 is a quad-witching day (next week = Christmas week)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import numpy as np, pandas as pd, yfdl
c = yfdl.close(["SPY", "QQQ", "IWM"], start="1999-12-01")
wk = c.resample("W-FRI").last().pct_change().dropna(how="all")
def third_fri(y, m):
    d = pd.Timestamp(y, m, 1); d += pd.Timedelta(days=(4 - d.weekday()) % 7); return d + pd.Timedelta(days=14)
qw = {third_fri(y, m) for y in range(2000, 2027) for m in (3, 6, 9, 12)}
lab = pd.Series("other", index=wk.index)
for d in qw:
    if d in lab.index: lab[d] = "witch_week"
    nxt = d + pd.Timedelta(days=7)
    if nxt in lab.index: lab[nxt] = "week_after"
rows = []
for s in c.columns:
    for per, a, b in (("2000-12", "2000", "2012"), ("2013-26", "2013", "2026")):
        x = wk[s][a:b]; l = lab[a:b]; o = x[l == "other"]
        for k in ("witch_week", "week_after"):
            e = x[l == k]
            t = (e.mean() - o.mean()) / np.sqrt(e.var() / len(e) + o.var() / len(o))
            rows.append(dict(sym=s, window=k, period=per, n=len(e), mean_bp=round(e.mean() * 1e4, 1), other_bp=round(o.mean() * 1e4, 1), t=round(t, 2)))
r = pd.DataFrame(rows)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "m3_quad_witching.md"), "w") as f:
    f.write("# Quad witching weeks (17 Dec 2026, run K)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + r.to_markdown(index=False) + "\n")
print(r.to_string())
