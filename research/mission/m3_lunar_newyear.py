"""17 Dec 2026 (run M): Lunar New Year windows on US-listed Asia ETFs (academic 'Chinese New Year' pre-holiday effect).
Fixed in advance: CNY date from lunardate. Windows: PRE = close 6 trading days before the first US trading day on/after CNY
-> close of the last trading day before CNY (5 days); POST = close of last day before CNY -> close 5 trading days later.
ETFs EWH, EWT, EWS, EWY, FXI (EWM for breadth). Excess vs the same ETF's average 5-day return. Halves 2000-12 / 2013-26.
Pass = same sign, |t| >= 2 in both halves after 0.10% round-trip cost (t over yearly events, n ~13 each)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import numpy as np, pandas as pd, yfdl
from lunardate import LunarDate
syms = ["EWH", "EWT", "EWS", "EWY", "FXI", "EWM"]
c = yfdl.close(syms, start="1999-06-01")
idx = c.index
rows = []
for s in syms:
    x = c[s].dropna(); ix = x.index
    base5 = (x.shift(-5) / x - 1).mean()
    ev = {"pre": [], "post": []}
    for y in range(2000, 2027):
        d = pd.Timestamp(LunarDate(y, 1, 1).to_solar_date())
        k = ix.searchsorted(d)          # first trading day on/after CNY
        if k < 6 or k + 5 >= len(ix): continue
        last = k - 1
        ev["pre"].append((y, x.iloc[last] / x.iloc[last - 5] - 1 - base5 - 0.001))
        ev["post"].append((y, x.iloc[last + 5] / x.iloc[last] - 1 - base5 - 0.001))
    for w, e in ev.items():
        e = pd.Series(dict(e))
        for per, a, b in (("2000-12", 2000, 2012), ("2013-26", 2013, 2026)):
            z = e[(e.index >= a) & (e.index <= b)]
            if len(z) < 5: continue
            t = z.mean() / (z.std() / np.sqrt(len(z)))
            rows.append(dict(sym=s, window=w, period=per, n=len(z), net_excess_bp=round(z.mean() * 1e4, 1), hit=round((z > 0).mean(), 2), t=round(t, 2)))
r = pd.DataFrame(rows)
piv = r.pivot_table(index=["sym", "window"], columns="period", values="t")
ok = piv[(np.sign(piv.iloc[:, 0]) == np.sign(piv.iloc[:, 1])) & (piv.abs().min(axis=1) >= 2)]
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "m3_lunar_newyear.md"), "w") as f:
    f.write("# Lunar New Year windows on Asia ETFs (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + r.to_markdown(index=False)
            + f"\n\nCells passing both halves: {len(ok)}\n" + (ok.to_markdown() if len(ok) else "") + "\n")
print(r.to_string()); print("PASS cells:", len(ok))
# pooled: equal-weight basket of the 6 ETFs, PRE window, per year (one event per year -> honest n)
bk = []
for y in range(2000, 2027):
    d = pd.Timestamp(LunarDate(y, 1, 1).to_solar_date()); vals = []
    for s in syms:
        x = c[s].dropna(); ix = x.index; k = ix.searchsorted(d)
        if k < 6 or k >= len(ix) or ix[0] > d - pd.Timedelta(days=30): continue
        vals.append(x.iloc[k - 1] / x.iloc[k - 6] - 1 - (x.shift(-5) / x - 1).mean() - 0.001)
    if vals: bk.append((y, np.mean(vals)))
bk = pd.Series(dict(bk)); lines = []
for per, a, b in (("2000-12", 2000, 2012), ("2013-26", 2013, 2026), ("2019-26", 2019, 2026)):
    z = bk[(bk.index >= a) & (bk.index <= b)]
    lines.append(f"basket PRE {per}: n {len(z)}, net excess {z.mean()*1e4:.0f} bp, hit {(z>0).mean():.2f}, t {z.mean()/(z.std()/np.sqrt(len(z))):.2f}")
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "m3_lunar_newyear.md"), "a") as f:
    f.write("\n## Pooled basket (6 ETFs equal weight), PRE window\n\n" + "\n".join("- " + l for l in lines) + "\n\nYearly: " + ", ".join(f"{y} {v*1e4:.0f}" for y, v in bk.items()) + "\n")
print("\n".join(lines)); print(bk.round(4).to_dict())
