"""17 Dec 2026 (run M): ECB decision-day drift (European analogue of the decayed pre-FOMC drift). NEW data: ecb_dates.csv
(ecb.europa.eu decision press releases 1999-2026, ecb_dates_fetch.py). Fixed in advance: close-to-close return on the decision day
(day 0) and the day before (day -1) vs all other days. Assets: Euro Stoxx 50 (^STOXX50E), DAX (^GDAXI), EZU (USD), EURUSD=X.
Halves 2002-13 / 2014-26 (Welch t). Pass = same sign and |t| >= 2 in both halves (and > 0.10% round-trip cost per event)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import numpy as np, pandas as pd, yfdl
H = os.path.dirname(os.path.abspath(__file__))
ev = pd.to_datetime(pd.read_csv(os.path.join(H, "ecb_dates.csv")).date)
c = yfdl.close(["^STOXX50E", "^GDAXI", "EZU", "EURUSD=X"], start="2001-06-01")
rows = []
for s in c.columns:
    r = c[s].dropna().pct_change().dropna(); ix = r.index
    d0 = set(d for d in ev if d in ix)
    dm1 = set(ix[ix.get_loc(d) - 1] for d in d0 if ix.get_loc(d) > 0)
    for per, a, b in (("2002-13", "2002", "2013"), ("2014-26", "2014", "2026")):
        x = r[a:b]
        for name, S in (("day0", d0), ("day-1", dm1)):
            m = x.index.isin(list(S)); e = x[m]; o = x[~x.index.isin(list(d0 | dm1))]
            t = (e.mean() - o.mean()) / np.sqrt(e.var() / len(e) + o.var() / len(o))
            rows.append(dict(asset=s, window=name, period=per, n=len(e), mean_bp=round(e.mean() * 1e4, 1), other_bp=round(o.mean() * 1e4, 1),
                             hit=round((e > 0).mean(), 2), t=round(t, 2)))
r = pd.DataFrame(rows)
piv = r.pivot_table(index=["asset", "window"], columns="period", values="t")
ok = piv[(np.sign(piv.iloc[:, 0]) == np.sign(piv.iloc[:, 1])) & (piv.abs().min(axis=1) >= 2)]
with open(os.path.join(H, "m3_ecb_day.md"), "w") as f:
    f.write("# ECB decision-day drift (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + r.to_markdown(index=False) + f"\n\nCells passing: {len(ok)}\n")
print(r.to_string()); print("PASS", len(ok))
# pooled day-1 (2002-26) per asset, for the watch decision
lines = []
for s in c.columns:
    r_ = c[s].dropna().pct_change().dropna(); ix = r_.index
    d0 = [d for d in ev if d in ix and d.year >= 2002]; dm1 = [ix[ix.get_loc(d) - 1] for d in d0]
    e = r_[r_.index.isin(dm1)]; o = r_["2002":][~r_["2002":].index.isin(dm1 + d0)]
    lines.append(f"{s} day-1 2002-26: n {len(e)}, {e.mean()*1e4:.1f} bp vs {o.mean()*1e4:.1f}, t {(e.mean()-o.mean())/np.sqrt(e.var()/len(e)+o.var()/len(o)):.2f}")
with open(os.path.join(H, "m3_ecb_day.md"), "a") as f: f.write("\nPooled:\n" + "\n".join("- " + l for l in lines) + "\n")
print("\n".join(lines))
