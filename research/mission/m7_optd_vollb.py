"""17 Dec 2026 (run M): option D vol lookback robustness. Live: 21-day realized vol of QQQ at month-end. Variants 10 / 42 / 63 days
and EWMA (lambda 0.94). Same rule otherwise (optd_shadow.run with patched weights). Pre-registered: change only if a variant beats 21d
by Sharpe >= +0.05 in BOTH 2005-15 and 2016-26; otherwise this is a robustness check of the live choice."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import numpy as np, pandas as pd, yfdl, optd_shadow as o
P = yfdl.close(["QQQ", "TLT", "GLD", "SHY"], start="2003-01-01").dropna()
orig = o.weights
def make(kind):
    def w(px):
        R = px.pct_change(); idx = px.index
        vol = (R["QQQ"].ewm(alpha=0.06).std() if kind == "ewma" else R["QQQ"].rolling(kind).std()) * np.sqrt(252)
        mom = px / px.shift(126) - 1
        me = [idx[idx <= d][-1] for d in px.resample("ME").last().index if idx[idx <= d].size]
        rows = {}
        for d in me:
            q = min(1.0, 0.15 / vol.loc[d]) if vol.loc[d] > 0 else 0.0
            ww = {"QQQ": 0.5 * q, "TLT": 0.0, "GLD": 0.0, "SHY": 0.5 * (1 - q)}
            m = mom.loc[d, ["TLT", "GLD"]].dropna(); m = m[m > 0]
            if len(m): ww[m.idxmax()] += 0.5
            else: ww["SHY"] += 0.5
            rows[d] = ww
        return pd.DataFrame(rows).T
    return w
def st(r):
    eq = (1 + r).cumprod(); y = len(r) / 252
    return dict(cagr=round((eq.iloc[-1] ** (1 / y) - 1) * 100, 1), sharpe=round(r.mean() / r.std() * np.sqrt(252), 2), dd=round((eq / eq.cummax() - 1).min() * 100, 1))
rows = []
for k in (10, 21, 42, 63, "ewma"):
    o.weights = make(k); r, W, _ = o.run(P, start=P.index[0])
    for per, a, b in (("2005-15", "2005", "2015"), ("2016-26", "2016", "2026")):
        rows.append(dict(vol=k, period=per, **st(r[a:b])))
o.weights = orig
t = pd.DataFrame(rows)
open(__file__.replace(".py", ".md"), "w").write("# Option D vol lookback (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + t.to_markdown(index=False) + "\n")
print(t.to_string())
