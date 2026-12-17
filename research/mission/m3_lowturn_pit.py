"""17 Dec 2026 (run M, copy of m3_mom_pit.py run K): LOW-TURNOVER stock anomalies on POINT-IN-TIME S&P 500, monthly, decile vs EW:
ltrev = bottom decile of the 36-month return skipping the last 12 (DeBondt-Thaler long-term reversal, t-1008..t-252),
rev1m = bottom decile of last-month return (1-month reversal), fip = 'frog in the pan' smooth momentum: top 12-1 tercile, then the
fifth with the most positive days (Da-Gurun-Warachka). Needs >= 1010 days for ltrev (else excluded). Same pass rule.
Original doc of the copied script: re-check of stock momentum on POINT-IN-TIME S&P 500 members (12 Dec test was 'not proven, survivorship').
Monthly at the last close: rank members (>= 260 days of data) by 12-1 month return (skip last month) and by 6-1; hold the top
decile equal weight for one month. Benchmark = equal-weight of all members (same data, same survivorship). Cost 0.10% per unit
of one-way turnover. Also the 'MAX' lottery effect: bottom decile by max daily return of the last month vs all.
Delisted inside a month: last price carried (return to delisting). Pass = excess t >= 2 and Sharpe of excess >= 0.5 in both
2005-14 and 2015-26 (alpha vs EW, monthly)."""
import os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
C = pd.read_pickle("/tmp/taxloss_close.pkl").dropna(axis=1, how="all")
mem = pd.read_csv(os.path.join(H, "sp500_members_wiki.csv")); chg = pd.read_csv(os.path.join(H, "sp500_changes_wiki.csv"))
chg["d"] = pd.to_datetime(chg["Effective Date"], errors="coerce"); chg = chg.dropna(subset=["d"]).sort_values("d", ascending=False)
cur = set(mem.Symbol.str.replace(".", "-", regex=False))
def members(at):
    s = set(cur)
    for _, r in chg[chg.d > at].iterrows():
        if isinstance(r.Added_Ticker, str): s.discard(r.Added_Ticker.replace(".", "-"))
        if isinstance(r.Removed_Ticker, str): s.add(r.Removed_Ticker.replace(".", "-"))
    return s
idx = C.index
me = pd.Series(idx, index=idx).groupby(idx.to_period("M")).last()
me = me[me >= pd.Timestamp("2005-01-01")]
R = C.pct_change(fill_method=None)
res, prev_w = [], {}
for i in range(len(me) - 1):
    t0, t1 = me.iloc[i], me.iloc[i + 1]
    m = [s for s in members(t0) if s in C.columns]
    hist = C.loc[:t0, m]
    ok = (hist.notna().sum() >= 260) & hist.iloc[-1].notna()
    m = [s for s in m if ok[s]]
    p = C.loc[:t0, m]
    r121 = p.iloc[-22] / p.iloc[-253] - 1
    r61 = p.iloc[-22] / p.iloc[-127] - 1
    r1 = p.iloc[-1] / p.iloc[-22] - 1
    lt = (p.iloc[-253] / p.iloc[-1009] - 1) if len(p) > 1010 else pd.Series(dtype=float)
    pos = (R.loc[:t0, m].iloc[-252:-21] > 0).mean()
    top3 = r121[r121 >= r121.quantile(2 / 3)].index
    fipsc = pos[top3]
    seg = C.loc[t0:t1, m].ffill()
    fwd = seg.iloc[-1] / seg.iloc[0] - 1
    ew = fwd.mean()
    row = dict(month=t1, ew=ew)
    for name, score, top in (("ltrev", lt, False), ("rev1m", r1, False), ("fip", fipsc, True)):
        sc = score.dropna()
        q = sc.quantile((0.8 if name == "fip" else 0.9) if top else 0.1)
        pick = sc[sc >= q].index if top else sc[sc <= q].index
        w = {s: 1 / len(pick) for s in pick}
        pw = prev_w.get(name, {})
        turn = sum(abs(w.get(s, 0) - pw.get(s, 0)) for s in set(w) | set(pw)) / 2
        prev_w[name] = w
        row[name] = fwd[pick].mean() - turn * 0.001 * 2
    res.append(row)
r = pd.DataFrame(res).set_index("month")
rows = []
for name in ("ltrev", "rev1m", "fip"):
    x = r[name] - r.ew
    for per, a, b in (("2005-14", "2005", "2014"), ("2015-26", "2015", "2026")):
        s = x[a:b]; raw = r[name][a:b]; e = r.ew[a:b]
        rows.append(dict(rule=name, period=per, months=len(s), excess_pct_yr=round(s.mean() * 1200, 1), t=round(s.mean() / s.std() * np.sqrt(len(s)), 2),
                         ex_sharpe=round(s.mean() / s.std() * np.sqrt(12), 2), sharpe=round(raw.mean() / raw.std() * np.sqrt(12), 2),
                         ew_sharpe=round(e.mean() / e.std() * np.sqrt(12), 2),
                         maxdd=round(((1 + raw).cumprod() / (1 + raw).cumprod().cummax() - 1).min() * 100, 1)))
o = pd.DataFrame(rows)
yr = (r.groupby(r.index.year).apply(lambda g: ((1 + g).prod() - 1) * 100)).round(1)
with open(os.path.join(H, "m3_lowturn_pit.md"), "w") as f:
    f.write("# Low-turnover stock anomalies on point-in-time S&P 500 (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n")
    f.write(o.to_markdown(index=False) + "\n\nPer year (%):\n\n" + yr.to_markdown() + "\n")
print(o.to_string()); print(yr.to_string())
