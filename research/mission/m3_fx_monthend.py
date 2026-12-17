"""17 Dec 2026 (run K): FX month-end hedge-rebalancing flow (Melvin & Prins 2015 idea). Foreign holders of US stocks hedge USD;
if US stocks beat foreign stocks during the month, hedges must be topped up = SELL USD into the month-end fix (and vice versa).
Rule fixed in advance: at the close of the 4th-last trading day (same clock as tme), signal = SPY month-to-date return minus EFA
month-to-date return (USD). If > 0 -> long FXE (euro up / USD down) to the last trading day's close; if < 0 -> short FXE.
Also UUP (USD index fund, sign flipped) and EURUSD=X. Cost 0.10% round trip (FXE/UUP are thinner than SPY).
Pass = t >= 2 and Sharpe >= 0.8 in both 2006-15 and 2016-26 (stand-alone sleeve)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import numpy as np, pandas as pd, yfdl

c = yfdl.close(["SPY", "EFA", "FXE", "UUP", "EURUSD=X"], start="2003-01-01").ffill()
idx = c.index
ym = idx.to_period("M")
rows, trades = [], []
for m in sorted(set(ym))[:-1]:
    days = idx[ym == m]
    if len(days) < 10: continue
    d4, dl = days[-4], days[-1]
    prev_end = idx[idx < days[0]]
    if len(prev_end) == 0: continue
    p0 = prev_end[-1]
    rel = (c.at[d4, "SPY"] / c.at[p0, "SPY"]) - (c.at[d4, "EFA"] / c.at[p0, "EFA"])
    sg = 1 if rel > 0 else -1
    rec = dict(month=str(m), rel=rel)
    for s, flip in (("FXE", 1), ("UUP", -1), ("EURUSD=X", 1)):
        a, b = c.at[d4, s], c.at[dl, s]
        if np.isnan(a) or np.isnan(b): rec[s] = np.nan; continue
        rec[s] = sg * flip * (b / a - 1) - 0.0010
        rec[s + "_raw"] = flip * (b / a - 1)   # euro-up direction, unconditional
    trades.append(rec)
t = pd.DataFrame(trades); t["year"] = t.month.str[:4].astype(int)
def st(x):
    x = x.dropna()
    if len(x) < 10: return dict(n=len(x))
    return dict(n=len(x), mean_bp=round(x.mean() * 1e4, 1), hit=round((x > 0).mean() * 100), t=round(x.mean() / x.std() * np.sqrt(len(x)), 2),
                sharpe_ann=round(x.mean() / x.std() * np.sqrt(12), 2))
for s in ("FXE", "UUP", "EURUSD=X"):
    for per, a, b in (("2003-05", 2003, 2005), ("2006-15", 2006, 2015), ("2016-26", 2016, 2026)):
        sub = t[(t.year >= a) & (t.year <= b)]
        rows.append(dict(asset=s, period=per, **st(sub[s])))
        # strong-signal half: |rel| above median
        strong = sub[sub.rel.abs() > t.rel.abs().median()]
        rows.append(dict(asset=s + " |rel|>median", period=per, **st(strong[s])))
r = pd.DataFrame(rows)
# Sharpe here = per-window Sharpe annualised by 12 windows/yr (sleeve is in the market ~3 days/month)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "m3_fx_monthend.md")
with open(out, "w") as f:
    f.write("# FX month-end hedge-rebalancing flow (17 Dec 2026, run K)\n\n" + __doc__.split("\n", 1)[1] + "\n\n")
    f.write("Per window (day -4 close -> last day close), after 0.10% cost. sharpe_ann = window mean/sd x sqrt(12).\n\n")
    f.write(r.to_markdown(index=False) + "\n")
print(r.to_string())
