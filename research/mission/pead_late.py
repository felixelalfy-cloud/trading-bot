"""12 Dec 2026 pm (worker): if the engine misses the reaction day (late/failed cron), is a late PEAD entry still worth it?
Live-rule events (gap >= 5%, held, beat), split strong / weak. Entry at the close of reaction day + L (L = 0, 1, 2, 3),
hold 40 trading days from entry. 40d excess vs SPY minus the survivorship baseline, 0.1% round trip. Per period, both universes."""
import numpy as np, pandas as pd
px = pd.read_pickle('/tmp/claude-0/pead_oc.pkl'); C = px['Close']; idx = C.index
f40 = C.shift(-40) / C - 1; ex = f40.sub(f40['SPY'], axis=0) * 100
rows = []
for nm, f in [("live107", "pead_events.csv"), ("unseen239", "pead_events_wide.csv")]:
    e = pd.read_csv(f, parse_dates=["day"]); names = [s for s in e.sym.unique() if s in C.columns]
    e = e[(e.gap >= 5) & e.held & (e.surprise > 0) & e.sym.isin(C.columns)].copy(); e["strong"] = (e.gap >= 10) | (e.surprise >= 10)
    e["i"] = idx.searchsorted(e.day.values); e = e[e.i + 45 < len(idx)]
    for L in (0, 1, 2, 3):
        e[f"L{L}"] = [ex.iat[i + L, C.columns.get_loc(s)] - 0.1 for i, s in zip(e.i, e.sym)]
    for per, (a, b) in {"04-12": ("2004", "2012"), "13-19": ("2013", "2019"), "20-26": ("2020", "2026")}.items():
        base = np.nanmean(ex.loc[a:b, names].values); g = e[(e.day >= a) & (e.day <= b + "-12-31")]
        for k, gg in [("strong", g[g.strong]), ("weak", g[~g.strong])]:
            rows.append(dict(set=nm, per=per, events=k, n=len(gg), **{f"edge_L{L}": round(gg[f"L{L}"].mean() - base, 2) for L in range(4)}))
T = pd.DataFrame(rows); md = ["# Late PEAD entries (12 Dec 2026 pm, worker)", "", "edge_Lk = entry k days after the reaction day.", "", T.to_markdown(index=False)]
open("pead_late.md", "w").write("\n".join(md)); print("\n".join(md))
