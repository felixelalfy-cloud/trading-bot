"""12 Dec 2026 (worker): strong PEAD events only (gap >= 10% OR surprise >= 10%, plus live rule: gap >= 5%, held, beat)
on the 246 UNSEEN names, per period, with week-clustered t (weekly mean of x40) -> can the paper universe be widened
for strong events only? Pass = positive in all 3 periods and pooled clustered t >= 2."""
import numpy as np, pandas as pd
rows = []
for nm, f in [("live107", "pead_events.csv"), ("unseen246", "pead_events_wide.csv")]:
    e = pd.read_csv(f, parse_dates=["day"]); e = e[(e.gap >= 5) & (e.held) & (e.surprise > 0)].dropna(subset=["x40"]).copy()
    e = e[(e.gap >= 10) | (e.surprise >= 10)]; e["wk"] = e.day.dt.to_period("W")
    e["per"] = pd.cut(e.day.dt.year, [2000, 2012, 2019, 2030], labels=["04-12", "13-19", "20-26"])
    for per, g in list(e.groupby("per", observed=True)) + [("all", e)]:
        w = g.groupby("wk").x40.mean()
        rows.append(dict(set=nm, per=per, events=len(g), per_year=round(len(g) / (g.day.dt.year.nunique() or 1), 1),
                         mean_x40=round(g.x40.mean(), 2), median=round(g.x40.median(), 2), win=round((g.x40 > 0).mean() * 100),
                         weeks=len(w), clustered_t=round(w.mean() / w.std() * np.sqrt(len(w)), 2)))
T = pd.DataFrame(rows); md = ["# Strong PEAD events only, live vs unseen names (12 Dec 2026, worker)", "",
     "x40 = 40-day excess vs SPY in % (after cost, as in pead_events*.csv).", "", T.to_markdown(index=False)]
open("pead_strong_wide.md", "w").write("\n".join(md)); print("\n".join(md))
