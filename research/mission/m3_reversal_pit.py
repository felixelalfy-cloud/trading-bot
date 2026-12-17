"""17 Dec 2026 (run M): weekly short-term reversal on POINT-IN-TIME S&P 500 members (12 Dec test was on ETFs / survivor stocks).
Every Friday close: rank members (>= 60 days data) by last-week return, raw and SECTOR-relative (minus the GICS sector mean;
sector from the Wikipedia table, removed names = own group 'NA'). Hold the bottom decile (losers) equal weight to next Friday.
Benchmark = equal weight of all members. Cost 0.10% per unit one-way turnover (losers turn over ~90%/week -> ~9%/yr drag).
Pass = NET excess t >= 2 in both 2005-14 and 2015-26. Gross shown to see if any edge exists before costs."""
import os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
C = pd.read_pickle("/tmp/taxloss_close.pkl").dropna(axis=1, how="all")
mem = pd.read_csv(os.path.join(H, "sp500_members_wiki.csv")); chg = pd.read_csv(os.path.join(H, "sp500_changes_wiki.csv"))
chg["d"] = pd.to_datetime(chg["Effective Date"], errors="coerce"); chg = chg.dropna(subset=["d"]).sort_values("d", ascending=False)
cur = set(mem.Symbol.str.replace(".", "-", regex=False))
sec = dict(zip(mem.Symbol.str.replace(".", "-", regex=False), mem["GICS Sector"]))
def members(at):
    s = set(cur)
    for _, r in chg[chg.d > at].iterrows():
        if isinstance(r.Added_Ticker, str): s.discard(r.Added_Ticker.replace(".", "-"))
        if isinstance(r.Removed_Ticker, str): s.add(r.Removed_Ticker.replace(".", "-"))
    return s
W = C.resample("W-FRI").last()
W = W[W.index >= "2004-06-01"]
cnt = C.notna().rolling(60).sum().resample("W-FRI").last().reindex(W.index)
res, prev = [], {"raw": {}, "sec": {}}
for i in range(1, len(W) - 1):
    t0 = W.index[i]
    if t0 < pd.Timestamp("2005-01-01"): continue
    m = [s for s in members(t0) if s in W.columns and cnt.at[t0, s] >= 60 and pd.notna(W.iat[i, W.columns.get_loc(s)])]
    last = (W.iloc[i][m] / W.iloc[i - 1][m] - 1).dropna()
    fwd = (W.iloc[i + 1][last.index].fillna(W.iloc[i][last.index]) / W.iloc[i][last.index] - 1)
    ew = fwd.mean(); row = dict(week=W.index[i + 1], ew=ew)
    g = pd.Series({s: sec.get(s, "NA") for s in last.index})
    for name, sc in (("raw", last), ("sec", last - last.groupby(g).transform("mean"))):
        pick = sc[sc <= sc.quantile(0.1)].index
        w = {s: 1 / len(pick) for s in pick}
        to = sum(abs(w.get(s, 0) - prev[name].get(s, 0)) for s in set(w) | set(prev[name]))
        prev[name] = w
        row[name + "_gross"] = fwd[pick].mean() - ew
        row[name + "_net"] = fwd[pick].mean() - ew - 0.001 * to
    res.append(row)
r = pd.DataFrame(res).set_index("week")
rows = []
for per, a, b in (("2005-14", "2005", "2014"), ("2015-26", "2015", "2026")):
    z = r[a:b]
    for k in ("raw_gross", "raw_net", "sec_gross", "sec_net"):
        x = z[k]; rows.append(dict(period=per, series=k, weeks=len(x), ann_pct=round(x.mean() * 52 * 100, 1),
                                   t=round(x.mean() / x.std() * np.sqrt(len(x)), 2), sharpe=round(x.mean() / x.std() * np.sqrt(52), 2)))
o = pd.DataFrame(rows)
yr = r.groupby(r.index.year)[["raw_gross", "sec_gross", "sec_net"]].sum().mul(100).round(1)
with open(os.path.join(H, "m3_reversal_pit.md"), "w") as f:
    f.write("# Weekly reversal on point-in-time S&P 500 (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + o.to_markdown(index=False)
            + "\n\n## Per year (% excess vs equal weight)\n\n" + yr.to_markdown() + "\n")
print(o.to_string()); print(yr.tail(8))
