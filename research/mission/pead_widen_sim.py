"""12 Dec 2026 (worker): capacity-limited sim (max 5 open, 40 trading days ~ 56 calendar days): current paper PEAD
(107 names, strong 10% / weak 5%) vs the same + the 246 unseen names for STRONG events only (10%).
Output: excess vs SPY per year (sum of w * x40), trades/yr, per period. Pass = better in all 3 periods."""
import numpy as np, pandas as pd
def ev(f, src):
    e = pd.read_csv(f, parse_dates=["day"]); e = e[(e.gap >= 5) & (e.held) & (e.surprise > 0)].dropna(subset=["x40"]).copy()
    e["strong"] = (e.gap >= 10) | (e.surprise >= 10); e["src"] = src; return e
a = ev("pead_events.csv", "live"); b = ev("pead_events_wide.csv", "wide"); b = b[b.strong]
def sim(E, max_open=5, hold_days=56):
    E = E.sort_values(["day", "strong"], ascending=[True, False]); open_until = []; taken = []
    for _, r in E.iterrows():
        open_until = [d for d in open_until if d > r.day]
        if len(open_until) >= max_open: continue
        open_until.append(r.day + pd.Timedelta(days=hold_days)); taken.append(r)
    T = pd.DataFrame(taken); T["w"] = np.where(T.strong, 0.10, 0.05); T["pnl"] = T.w * T.x40; return T
rows = []
for nm, E in [("paper now (107, tilt)", a), ("107 + strong-only 246", pd.concat([a, b]))]:
    T = sim(E)
    for per, (y0, y1) in {"04-12": (2004, 2012), "13-19": (2013, 2019), "20-26": (2020, 2026)}.items():
        g = T[(T.day.dt.year >= y0) & (T.day.dt.year <= y1)]; yrs = y1 - y0 + 1
        rows.append(dict(variant=nm, per=per, trades_yr=round(len(g) / yrs, 1), excess_pct_yr=round(g.pnl.sum() / yrs, 2),
                         mean_x40=round(g.x40.mean(), 2), wide_share=round((g.src == "wide").mean() * 100)))
D = pd.DataFrame(rows); md = ["# Widen PEAD to unseen names for strong events? (12 Dec 2026, worker)", "", D.to_markdown(index=False)]
open("pead_widen_sim.md", "w").write("\n".join(md)); print("\n".join(md))
