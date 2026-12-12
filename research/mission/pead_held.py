"""12 Dec 2026 pm (worker): is the 'gap held' (price > open at 15:50) condition needed? Gap >= 5% + beat events, held vs faded,
all / strong only, edge after the survivorship baseline, per period, both universes."""
import numpy as np, pandas as pd
px = pd.read_pickle('/tmp/claude-0/pead_oc.pkl'); C = px['Close']
f40 = C.shift(-40) / C - 1; ex = f40.sub(f40['SPY'], axis=0) * 100
rows = []
for nm, f in [("live107", "pead_events.csv"), ("unseen239", "pead_events_wide.csv")]:
    e = pd.read_csv(f, parse_dates=["day"]); names = [s for s in e.sym.unique() if s in C.columns]
    e = e[(e.gap >= 5) & (e.surprise > 0)].dropna(subset=["x40"]).copy(); e["strong"] = (e.gap >= 10) | (e.surprise >= 10)
    for flt, g0 in [("held", e[e.held]), ("faded", e[~e.held]), ("strong held", e[e.held & e.strong]), ("strong faded", e[~e.held & e.strong])]:
        for per, (a, b) in {"04-12": ("2004", "2012"), "13-19": ("2013", "2019"), "20-26": ("2020", "2026")}.items():
            base = np.nanmean(ex.loc[a:b, names].values); g = g0[(g0.day >= a) & (g0.day <= b + "-12-31")]
            rows.append(dict(set=nm, events=flt, per=per, n=len(g), edge=round(g.x40.mean() - base, 2)))
T = pd.DataFrame(rows).pivot_table(index=["set", "events"], columns="per", values=["n", "edge"]).round(2)
md = ["# Gap held vs faded (12 Dec 2026 pm, worker)", "", "edge = 40d excess vs SPY minus survivorship baseline (%).", "", T.to_markdown()]
open("pead_held.md", "w").write("\n".join(md)); print("\n".join(md))
