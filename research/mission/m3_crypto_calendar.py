"""17 Dec 2026 (run K): crypto calendar effects (Alpaca paper trades crypto 24/7; the 12 Dec crypto test covered trend/dip only).
Daily UTC closes (Yahoo BTC-USD, ETH-USD). Tests fixed in advance: (a) day-of-week (7 cells per coin), (b) weekend (Fri close ->
Sun close) vs weekdays, (c) turn of month (last day + first 3 days). Alpaca crypto cost ~0.15-0.25%/side taker -> 0.40% round trip
per trade. Halves: 2015-20 / 2021-26 (ETH from 2018). Pass = same sign, t >= 2.5 in both halves (7 weekday cells = multiple tests)
AND mean > 0.40% per trade (one trade per signal day/window)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import numpy as np, pandas as pd, yfdl
c = yfdl.close(["BTC-USD", "ETH-USD"], start="2014-09-01")
r = c.pct_change(fill_method=None)
rows = []
def st(x):
    x = x.dropna()
    return dict(n=len(x), mean_pct=round(x.mean() * 100, 3), t=round(x.mean() / x.std() * np.sqrt(len(x)), 2) if len(x) > 2 else np.nan)
halves = (("2015-20", "2015", "2020"), ("2021-26", "2021", "2026"))
for s in c.columns:
    for per, a, b in halves:
        x = r[s][a:b]
        for wd in range(7):
            rows.append(dict(coin=s, test=f"dow {['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][wd]}", period=per, **st(x[x.index.dayofweek == wd])))
        # weekend window Fri close -> Sun close = Sat+Sun returns compounded, one trade per weekend
        wk = (1 + x).groupby(x.index.to_period("W-SUN")).apply(lambda g: (g[g.index.dayofweek >= 5]).prod() - 1)
        rows.append(dict(coin=s, test="weekend Fri->Sun", period=per, **st(wk)))
        ym = x.index.to_period("M")
        tomw = []
        for m in sorted(set(ym))[1:]:
            prev = x[ym == m - 1]; cur = x[ym == m]
            if len(prev) and len(cur) >= 3: tomw.append((1 + pd.concat([prev.iloc[-1:], cur.iloc[:3]])).prod() - 1)
        rows.append(dict(coin=s, test="turn of month (-1..+3)", period=per, **st(pd.Series(tomw))))
o = pd.DataFrame(rows)
pv = o.pivot_table(index=["coin", "test"], columns="period", values=["mean_pct", "t"])
ok = pv[((pv[("t", "2015-20")] >= 2.5) & (pv[("t", "2021-26")] >= 2.5) & (pv[("mean_pct", "2015-20")] > 0.4) & (pv[("mean_pct", "2021-26")] > 0.4))]
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "m3_crypto_calendar.md"), "w") as f:
    f.write("# Crypto calendar effects (17 Dec 2026, run K)\n\n" + __doc__.split("\n", 1)[1] + "\n\nGross per trade (before the 0.40% round trip):\n\n")
    f.write(pv.round(2).to_markdown() + f"\n\nPassing cells: {len(ok)}\n")
print(pv.round(2).to_string()); print("pass", len(ok))
