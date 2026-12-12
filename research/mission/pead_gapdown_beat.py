"""12 Dec 2026 pm (worker): 'beat but gapped down' (overreaction?) -> buy at the reaction-day close, hold 20/40 days.
Events: surprise > 0 and gap <= -5% (and variants: close recovered above open = 'held' flag). x20/x40 excess vs SPY minus the
survivorship baseline from pead_surv.md. Pass = positive in all 3 periods on BOTH universes and pooled clustered t >= 2."""
import numpy as np, pandas as pd
px = pd.read_pickle('/tmp/claude-0/pead_oc.pkl'); C = px['Close']
f40 = C.shift(-40) / C - 1; ex = f40.sub(f40['SPY'], axis=0) * 100
rows = []
for nm, f in [("live107", "pead_events.csv"), ("unseen239", "pead_events_wide.csv")]:
    e = pd.read_csv(f, parse_dates=["day"]); names = [s for s in e.sym.unique() if s in C.columns]
    e = e[(e.gap <= -5) & (e.surprise > 0)].dropna(subset=["x40"]).copy(); e["wk"] = e.day.dt.to_period("W")
    for flt, g0 in [("all", e), ("recovered (held)", e[e.held]), ("not recovered", e[~e.held])]:
        for per, (a, b) in {"04-12": ("2004", "2012"), "13-19": ("2013", "2019"), "20-26": ("2020", "2026"), "all": ("2004", "2026")}.items():
            base = np.nanmean(ex.loc[a:b, names].values); g = g0[(g0.day >= a) & (g0.day <= b + "-12-31")]
            w = g.groupby("wk").x40.mean() - base
            rows.append(dict(set=nm, events=flt, per=per, n=len(g), x40=round(g.x40.mean(), 2), edge=round(g.x40.mean() - base, 2),
                             clustered_t=round(w.mean() / w.std() * np.sqrt(len(w)), 2) if len(w) > 2 else None))
T = pd.DataFrame(rows); md = ["# Beat but gapped down (12 Dec 2026 pm, worker)", "", "edge = x40 minus survivorship baseline.", "", T.to_markdown(index=False)]
open("pead_gapdown_beat.md", "w").write("\n".join(md)); print("\n".join(md))
