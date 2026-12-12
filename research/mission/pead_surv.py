"""12 Dec 2026 pm (worker): survivorship check for PEAD. Both universes are TODAY's large caps, so their average 40-day
return vs SPY on ANY day is positive (winners became large). Baseline = mean 40d excess (stock/SPY) over all days of each
period; PEAD edge = strong/weak event x40 minus that baseline."""
import numpy as np, pandas as pd
px = pd.read_pickle('/tmp/claude-0/pead_oc.pkl'); C = px['Close']
f40 = C.shift(-40) / C - 1; ex = f40.sub(f40['SPY'], axis=0) * 100
rows = []
for nm, f in [("live107", "pead_events.csv"), ("unseen239", "pead_events_wide.csv")]:
    e = pd.read_csv(f, parse_dates=["day"]); names = [s for s in e.sym.unique() if s in C.columns]
    e = e[(e.gap >= 5) & e.held & (e.surprise > 0)].dropna(subset=["x40"]).copy(); e["strong"] = (e.gap >= 10) | (e.surprise >= 10)
    for per, (a, b) in {"04-12": ("2004", "2012"), "13-19": ("2013", "2019"), "20-26": ("2020", "2026")}.items():
        base = np.nanmean(ex.loc[a:b, names].values)
        g = e[(e.day >= a) & (e.day <= b + "-12-31")]
        for k, gg in [("strong", g[g.strong]), ("weak", g[~g.strong])]:
            rows.append(dict(set=nm, per=per, events=k, n=len(gg), x40=round(gg.x40.mean(), 2), baseline_any_day=round(base, 2),
                             edge_after_baseline=round(gg.x40.mean() - base, 2)))
T = pd.DataFrame(rows); md = ["# PEAD vs survivorship baseline (12 Dec 2026 pm, worker)", "", T.to_markdown(index=False)]
open("pead_surv.md", "w").write("\n".join(md)); print("\n".join(md))
