"""12 Dec 2026 (worker): follow-up to pead_filters.md: pooled tests for B (gap >= 10%) and C (surprise >= 10%), and the
date-clustered t (events in the same week are not independent). 'Sizing' idea: 1.5x weight for B-or-C events."""
import numpy as np, pandas as pd
rows = []
for nm, f in [("live107", "pead_events.csv"), ("unseen246", "pead_events_wide.csv")]:
    e = pd.read_csv(f, parse_dates=["day"]); e = e[(e.gap >= 5) & (e.held) & (e.surprise > 0)].dropna(subset=["x40"]).copy()
    e["B"] = e.gap >= 10; e["C"] = e.surprise >= 10; e["BC"] = e.B | e.C; e["wk"] = e.day.dt.to_period("W")
    for flt in ["B", "C", "BC"]:
        # clustered: weekly mean of in-minus-out is not possible per week (few events) -> use weekly means per group
        a = e[e[flt]].groupby("wk").x40.mean(); b = e[~e[flt]].groupby("wk").x40.mean()
        t = (a.mean() - b.mean()) / np.sqrt(a.var() / len(a) + b.var() / len(b))
        ain = e[e[flt]].x40; bout = e[~e[flt]].x40
        rows.append(dict(set=nm, filter=flt, n_in=len(ain), in_mean=round(ain.mean(), 2), n_out=len(bout), out_mean=round(bout.mean(), 2),
                         weekly_clustered_t=round(t, 2), in_t_vs0=round(a.mean() / a.std() * np.sqrt(len(a)), 2),
                         out_t_vs0=round(b.mean() / b.std() * np.sqrt(len(b)), 2)))
T = pd.DataFrame(rows); md = ["# PEAD B/C pooled (12 Dec 2026, worker)", "", T.to_markdown(index=False)]
open("pead_filters2.md", "w").write("\n".join(md)); print("\n".join(md))
