"""17 Dec 2026 (run K): option D 'timing luck' check. The frozen rule decides at the last trading day's close. Same rule decided k
trading days earlier/later (k = -10..+10; 1,000 EUR, 1.40 EUR/order, 10-pt band, 0.05% spread, SHY as cash). If Sharpe swings a lot
with k, the backtest leans on lucky dates. Periods 2006-15 / 2016-26."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "..", "tools"))
import numpy as np, pandas as pd, yfdl

px = yfdl.close(["QQQ", "TLT", "GLD", "SHY"], start="2004-06-01").dropna()
idx = px.index; R = px.pct_change().fillna(0)
vol = R["QQQ"].rolling(21).std() * np.sqrt(252); mom = px / px.shift(126) - 1
pos = pd.Series(np.arange(len(idx)), index=idx)
me = pos.groupby(idx.to_period("M")).max().values
def run(k, band=0.10, acct=1000.0, fee=1.40, spread=0.0005):
    dec = [idx[i + k] for i in me if 0 <= i + k < len(idx)]
    held = None; W = pd.DataFrame(0.0, index=idx, columns=px.columns); tk = pd.Series(0.0, index=idx); cur = None
    rows = {}
    for d in dec:
        if np.isnan(vol[d]) or np.isnan(mom.loc[d, "TLT"]): continue
        q = min(1.0, 0.15 / vol[d]); w = pd.Series({"QQQ": 0.5 * q, "TLT": 0.0, "GLD": 0.0, "SHY": 0.5 * (1 - q)})
        m = mom.loc[d, ["TLT", "GLD"]].dropna(); m = m[m > 0]
        if len(m): w[m.idxmax()] += 0.5
        else: w["SHY"] += 0.5
        if held is None: held = w.copy(); tk[d] = (w > 0).sum()
        else:
            ch = (w - held).abs() > band; ch["SHY"] = False
            if ch.any(): held[ch] = w[ch]; held["SHY"] = max(0.0, 1 - held.drop("SHY").sum()); tk[d] = ch.sum() + 1
        rows[d] = held.copy()
    Wd = pd.DataFrame(rows).T.reindex(idx).ffill().fillna(0)
    r = (Wd.shift(1).fillna(0) * R).sum(axis=1) - Wd.diff().abs().sum(axis=1).fillna(0) * spread - tk.shift(1).fillna(0) * fee / acct
    return r
out = []
for k in range(-10, 11, 2):
    r = run(k)
    for per, a, b in (("2006-15", "2006", "2015"), ("2016-26", "2016", "2026")):
        x = r[a:b]; eq = (1 + x).cumprod()
        out.append(dict(k=k, period=per, cagr=round((eq.iloc[-1] ** (252 / len(x)) - 1) * 100, 1),
                        sharpe=round(x.mean() / x.std() * np.sqrt(252), 2), maxdd=round((eq / eq.cummax() - 1).min() * 100, 1)))
o = pd.DataFrame(out)
pv = o.pivot(index="k", columns="period", values=["sharpe", "cagr", "maxdd"])
with open(os.path.join(H, "m7_optd_offset.md"), "w") as f:
    f.write("# Option D timing luck: decision day shifted by k trading days (17 Dec 2026, run K)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + pv.to_markdown() + "\n")
print(pv.to_string())
