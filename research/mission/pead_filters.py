"""12 Dec 2026 (worker): can a simple filter rescue PEAD's weak recent years? Live-rule events (gap>=5%, held, beat).
Filters fixed in advance: (A) SPY > SMA200 on the reaction day, (B) gap >= 10% vs 5-10%, (C) surprise >= 10% vs < 10%,
(D) QQQ 20d return < 0 (buying jumps in a falling market). Keep only if the 'in' group beats 'out' in all 3 periods on BOTH
the 107 live names and the 246 unseen names. Metric: x40 = 40-day excess vs SPY (%), mean and t."""
import numpy as np, pandas as pd, yfinance as yf
ix = yf.download(["SPY", "QQQ"], start="2003-01-01", end="2026-12-12", auto_adjust=True, progress=False)["Close"]
spy_up = ix["SPY"] > ix["SPY"].rolling(200).mean(); q20 = ix["QQQ"].pct_change(20)
def load(f):
    e = pd.read_csv(f, parse_dates=["day"]); e = e[(e.gap >= 5) & (e.held) & (e.surprise > 0)].dropna(subset=["x40"]).copy()
    d = e.day.values
    e["A"] = spy_up.reindex(e.day, method="ffill").values
    e["B"] = e.gap >= 10; e["C"] = e.surprise >= 10
    e["D"] = (q20.reindex(e.day, method="ffill") < 0).values
    e["per"] = pd.cut(e.day.dt.year, [2000, 2012, 2019, 2030], labels=["04-12", "13-19", "20-26"])
    return e
rows = []
for nm, f in [("live107", "pead_events.csv"), ("unseen246", "pead_events_wide.csv")]:
    e = load(f)
    for flt in "ABCD":
        for per, g in e.groupby("per", observed=True):
            a = g[g[flt] == True].x40; b = g[g[flt] == False].x40
            t = (a.mean() - b.mean()) / np.sqrt(a.var() / max(len(a), 2) + b.var() / max(len(b), 2))
            rows.append(dict(set=nm, filter=flt, per=per, n_in=len(a), in_mean=round(a.mean(), 2), n_out=len(b),
                             out_mean=round(b.mean(), 2), diff_t=round(t, 2)))
T = pd.DataFrame(rows)
keep = T.groupby("filter").apply(lambda g: bool((g.in_mean > g.out_mean).all()), include_groups=False)
md = ["# PEAD filters (fixed in advance; 12 Dec 2026, worker)", "",
      "A: SPY > SMA200. B: gap >= 10%. C: surprise >= 10%. D: QQQ 20d return < 0. 'in' = filter true.", "",
      T.to_markdown(index=False), "", "In beats out in all 6 cells: " + ", ".join(f"{k}={v}" for k, v in keep.items())]
open("pead_filters.md", "w").write("\n".join(md)); print("\n".join(md))
