"""12 Dec 2026 pm (worker): is the 'strong' cut (gap >= 10% OR surprise >= 10%) a lucky pick? Map of thresholds 7/10/15%
for gap and surprise: strong-group edge after the survivorship baseline and weak-group edge, unseen 239 names, 3 periods."""
import numpy as np, pandas as pd
px = pd.read_pickle('/tmp/claude-0/pead_oc.pkl'); C = px['Close']
f40 = C.shift(-40) / C - 1; ex = f40.sub(f40['SPY'], axis=0) * 100
rows = []
for nm, f in [("live107", "pead_events.csv"), ("unseen239", "pead_events_wide.csv")]:
    e = pd.read_csv(f, parse_dates=["day"]); names = [s for s in e.sym.unique() if s in C.columns]
    e = e[(e.gap >= 5) & e.held & (e.surprise > 0)].dropna(subset=["x40"]).copy()
    base = {per: np.nanmean(ex.loc[a:b, names].values) for per, (a, b) in {"04-12": ("2004", "2012"), "13-19": ("2013", "2019"), "20-26": ("2020", "2026")}.items()}
    e["per"] = pd.cut(e.day.dt.year, [2000, 2012, 2019, 2030], labels=["04-12", "13-19", "20-26"])
    e["adj"] = e.x40 - e.per.map(base).astype(float)
    for g in (7, 10, 15):
        for s in (5, 10, 20):
            st = (e.gap >= g) | (e.surprise >= s)
            row = dict(set=nm, gap_cut=g, sp_cut=s, strong_share=round(st.mean() * 100))
            for per in ["04-12", "13-19", "20-26"]:
                m = e.per == per; row[f"strong {per}"] = round(e.adj[m & st].mean(), 2); row[f"weak {per}"] = round(e.adj[m & ~st].mean(), 2)
            rows.append(row)
T = pd.DataFrame(rows); md = ["# PEAD strong-cut map (12 Dec 2026 pm, worker)", "", "Edge after the survivorship baseline, % per 40d.", "", T.to_markdown(index=False)]
open("pead_strong_map.md", "w").write("\n".join(md)); print("\n".join(md))
