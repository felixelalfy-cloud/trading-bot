# Shared helpers for the intraday NQ tests (orb_test.py, vwap_pullback_test.py).
import yfinance as yf, pandas as pd, numpy as np

MNQ = 2.0          # $ per NQ point for 1 MNQ
COST_PTS = 1.0     # NQ points per round trip (fees + slippage)
EVAL_DD = 1250     # 25K evaluation trailing max drawdown ($)

# News days skipped (FOMC decision, CPI, NFP), Nov 2024 - Dec 2026. Best effort from memory;
# 2025-26 dates shifted by the Oct-Nov 2025 government shutdown are marked (?) and both the
# original and the shifted date are skipped where unsure.
FOMC = "2024-11-07 2024-12-18 2025-01-29 2025-03-19 2025-05-07 2025-06-18 2025-07-30 2025-09-17 " \
       "2025-10-29 2025-12-10 2026-01-28 2026-03-18 2026-04-29 2026-06-17 2026-07-29 2026-09-16 " \
       "2026-10-28 2026-12-09"
CPI = "2024-11-13 2024-12-11 2025-01-15 2025-02-12 2025-03-12 2025-04-10 2025-05-13 2025-06-11 " \
      "2025-07-15 2025-08-12 2025-09-11 2025-10-15 2025-10-24 2025-11-13 2025-12-10 2025-12-18 " \
      "2026-01-13 2026-02-11 2026-02-13 2026-03-11 2026-04-10 2026-05-12 2026-06-10 2026-07-14 " \
      "2026-08-12 2026-09-11 2026-10-14 2026-11-10 2026-12-10"            # 2025-10/12, 2026-02 (?)
NFP = "2024-11-01 2024-12-06 2025-01-10 2025-02-07 2025-03-07 2025-04-04 2025-05-02 2025-06-06 " \
      "2025-07-03 2025-08-01 2025-09-05 2025-10-03 2025-11-07 2025-11-20 2025-12-05 2025-12-16 " \
      "2026-01-09 2026-02-06 2026-02-11 2026-03-06 2026-04-03 2026-05-08 2026-06-05 2026-07-02 " \
      "2026-08-07 2026-09-04 2026-10-02 2026-11-06 2026-12-04"            # 2025-10/11/12, 2026-02 (?)
NEWS = set((FOMC + " " + CPI + " " + NFP).split())

def load(interval, period):
    d = yf.download("NQ=F", period=period, interval=interval, progress=False)
    if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
    d = d[["Open", "High", "Low", "Close", "Volume"]].dropna()
    d.index = d.index.tz_convert("America/New_York")
    return d

def pf(x):
    x = np.asarray(x); return x[x > 0].sum() / -x[x < 0].sum() if (x < 0).any() else np.inf

def streak(x):
    best = cur = 0
    for v in x: cur = cur + 1 if v < 0 else 0; best = max(best, cur)
    return best

def report(name, tr, days):
    """tr: DataFrame with columns date (str), R_net, usd (1 MNQ, net). days: sorted list of tested days."""
    if tr is None or tr.empty: return [f"## {name}: no trades", ""]
    tr = tr.sort_values("date")
    eq = tr.usd.cumsum(); dd = (eq - np.maximum(eq.cummax(), 0)).min()
    mid = days[len(days) // 2]
    h1, h2 = tr[tr.date < mid], tr[tr.date >= mid]
    worst_day = tr.groupby("date").usd.sum().min()
    ok = tr.R_net.mean() > 0.15 and pf(tr.R_net) > 1.3 and h1.R_net.sum() > 0 and h2.R_net.sum() > 0
    by_m = tr.groupby(tr.date.str[:7]).agg(n=("R_net", "size"), R=("R_net", "sum"), usd=("usd", "sum"))
    months = "  ".join(f"{m}: n={int(r.n)} {r.R:+.1f}R ${r.usd:+.0f}" for m, r in by_m.iterrows())
    fit = lambda k: -dd * k < EVAL_DD
    why = (f"max DD ${-dd:,.0f} at 1 MNQ / ${-2*dd:,.0f} at 2 MNQ vs ${EVAL_DD} limit; "
           f"worst day ${worst_day*1:,.0f} / ${worst_day*2:,.0f}")
    edge = "" if ok else " - but no proven edge, so it would likely bleed out over time"
    return [f"## {name}",
            f"  trades {len(tr)}  win {np.mean(tr.R_net > 0)*100:.0f}%  avg {tr.R_net.mean():+.2f}R net  total {tr.R_net.sum():+.1f}R "
            f"(${tr.usd.sum():+,.0f} 1 MNQ)  PF {pf(tr.R_net):.2f}",
            f"  max DD ${dd:,.0f} (1 MNQ)  worst day ${worst_day:,.0f}  longest losing streak {streak(tr.R_net)}",
            f"  halves (split {mid}): 1st n={len(h1)} {h1.R_net.sum():+.1f}R | 2nd n={len(h2)} {h2.R_net.sum():+.1f}R",
            f"  by month: {months}",
            f"  VERDICT avg R>+0.15 & PF>1.3 & both halves positive: {'YES' if ok else 'NO'}",
            f"  25K eval ($1,250 trailing DD): 1 MNQ {'YES' if fit(1) else 'NO'}, 2 MNQ {'YES' if fit(2) else 'NO'} - {why}{edge}", ""]
