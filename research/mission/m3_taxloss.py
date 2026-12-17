"""17 Dec 2026 (run K): year-end tax-loss-selling reversal in S&P 500 stocks (timely: the window opens now).
Rule fixed in advance: entry at the close of the last trading day <= 18 Dec; losers = bottom decile of the point-in-time S&P 500
by return from the last close of the previous year to entry (needs >= 200 days of data); exit at the close of the 10th trading
day of January. Measure: equal-weight loser basket minus equal-weight all members (same window), after 0.10% round trip.
Also winners decile and the loser-minus-winner spread. Point-in-time membership = Dec 2025 Wikipedia list with later adds
removed and later removals put back (sp500_changes_wiki.csv); names with no Yahoo data (mostly acquired) are missing ->
some survivorship left (bankrupt losers missing biases losers UP). Pass = t >= 2 in both 2005-14 and 2015-25 (one obs per year
-> use per-stock clustered by year? no: one basket return per year, t over years; so need a big effect)."""
import os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, yfinance as yf

H = os.path.dirname(os.path.abspath(__file__))
mem = pd.read_csv(os.path.join(H, "sp500_members_wiki.csv"))
chg = pd.read_csv(os.path.join(H, "sp500_changes_wiki.csv"))
chg["d"] = pd.to_datetime(chg["Effective Date"], errors="coerce")
chg = chg.dropna(subset=["d"])
cur = set(mem.Symbol.str.replace(".", "-", regex=False))
def members(at):
    s = set(cur)
    for _, r in chg[chg.d > at].sort_values("d", ascending=False).iterrows():
        a, rm = r.Added_Ticker, r.Removed_Ticker
        if isinstance(a, str): s.discard(a.replace(".", "-"))
        if isinstance(rm, str): s.add(rm.replace(".", "-"))
    return s
allsyms = sorted(cur | {x.replace(".", "-") for x in chg.Removed_Ticker.dropna()})
cache = os.path.join("/tmp", "taxloss_close.pkl")
if os.path.exists(cache): C = pd.read_pickle(cache)
else:
    parts = []
    for i in range(0, len(allsyms), 100):
        d = yf.download(allsyms[i:i + 100], start="2004-01-01", auto_adjust=True, progress=False, threads=True)["Close"]
        parts.append(d)
    C = pd.concat(parts, axis=1); C = C.loc[:, ~C.columns.duplicated()]; C.to_pickle(cache)
C = C.dropna(axis=1, how="all")
print("symbols with data", C.shape[1], "of", len(allsyms))
idx = C.index
rows = []
for y in range(2005, 2026):
    prev = idx[idx <= pd.Timestamp(f"{y-1}-12-31")][-1]
    ent = idx[idx <= pd.Timestamp(f"{y}-12-18")][-1]
    jan = idx[(idx >= pd.Timestamp(f"{y+1}-01-01"))]
    if len(jan) < 10: continue
    ex = jan[9]
    m = [s for s in members(ent) if s in C.columns]
    sub = C.loc[prev:ex, m]
    ok = sub.loc[:ent].notna().sum() >= 200
    ok &= sub.loc[ent].notna() & sub.loc[prev].notna()
    m = [s for s in m if ok.get(s, False)]
    ytd = C.loc[ent, m] / C.loc[prev, m] - 1
    fwd = (C.loc[ex, m] / C.loc[ent, m] - 1)
    fwd = fwd.fillna(C.loc[ent:ex, m].ffill().iloc[-1] / C.loc[ent, m] - 1)   # delisted inside window: last price
    q = ytd.quantile([0.1, 0.9])
    los, win = fwd[ytd <= q.iloc[0]], fwd[ytd >= q.iloc[1]]
    rows.append(dict(year=y, n=len(m), ew=fwd.mean(), losers=los.mean(), winners=win.mean(),
                     los_x=los.mean() - fwd.mean() - 0.001, lmw=los.mean() - win.mean() - 0.002, los_ytd=ytd[ytd <= q.iloc[0]].mean()))
r = pd.DataFrame(rows)
def st(x):
    return dict(years=len(x), mean_pct=round(x.mean() * 100, 2), hit=round((x > 0).mean() * 100), t=round(x.mean() / x.std() * np.sqrt(len(x)), 2))
out = []
for per, a, b in (("2005-14", 2005, 2014), ("2015-25", 2015, 2025), ("all", 2005, 2025)):
    s = r[(r.year >= a) & (r.year <= b)]
    out.append(dict(stat="losers - all (after cost)", period=per, **st(s.los_x)))
    out.append(dict(stat="losers - winners (after cost)", period=per, **st(s.lmw)))
o = pd.DataFrame(out)
rr = r.copy()
for c in ("ew", "losers", "winners", "los_x", "lmw", "los_ytd"): rr[c] = (rr[c] * 100).round(2)
with open(os.path.join(H, "m3_taxloss.md"), "w") as f:
    f.write("# Year-end tax-loss reversal, S&P 500 point-in-time (17 Dec 2026, run K)\n\n" + __doc__.split("\n", 1)[1] + "\n\n")
    f.write(o.to_markdown(index=False) + "\n\nPer year (% over ~3.5 weeks):\n\n" + rr.to_markdown(index=False) + "\n")
print(o.to_string()); print(rr.to_string())
