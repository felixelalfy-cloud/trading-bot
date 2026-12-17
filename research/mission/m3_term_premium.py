"""17 Dec 2026 (run J): NEW data - Kim-Wright 10y term premium (FRED THREEFYTP10, daily, Fed board model).
Q1: does the term-premium level or 1m change predict TLT (and VGLT-like long bonds) next month? (month-end signal, 1-day lag)
Q2: is the live tme sleeve (last 3 trading days, long bonds) stronger when the term premium is high / rising? (sizing idea)
Halves 2003-14 / 2015-26. Caveat: model estimate (some hindsight in the fitted parameters)."""
import io, urllib.request, numpy as np, pandas as pd, yfinance as yf
t = urllib.request.urlopen("https://fred.stlouisfed.org/graph/fredgraph.csv?id=THREEFYTP10", timeout=60).read().decode()
tp = pd.to_numeric(pd.read_csv(io.StringIO(t), index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna()
px = yf.download(["TLT"], start="2002-08-01", auto_adjust=True, progress=False, threads=False)["Close"]
px = px["TLT"] if isinstance(px, pd.DataFrame) else px
tpd = tp.reindex(px.index, method="ffill").shift(1)
me = px.groupby(px.index.to_period("M")).tail(1).index
mr = px.loc[me].pct_change().shift(-1)                      # next month return from month-end close
S = pd.DataFrame({"r": mr, "lvl": tpd.loc[me], "chg": tpd.loc[me] - tpd.shift(21).loc[me]}).dropna()
def tst(y, x):
    xs = (x - x.mean()) / x.std(); b = np.polyfit(xs, y, 1)[0]; e = y - (b * xs + y.mean()); return b * 1e4, b / (e.std() / np.sqrt(len(y)))
out = ["# Term premium (Kim-Wright 10y) -> long bonds (17 Dec 2026, run J)", "", f"data to {tp.index[-1]:%Y-%m-%d}; now {tp.iloc[-1]:.2f}% "
       f"(1m change {tp.iloc[-1]-tp.iloc[-22]:+.2f}).", "", "## Q1 next-month TLT", "| half | n | beta level bp/z | t | beta 1m change bp/z | t |", "|---|---|---|---|---|---|"]
for lo, hi in (("2003", "2014"), ("2015", "2026")):
    d = S.loc[lo:hi]; a = tst(d.r.values, d.lvl.values); b = tst(d.r.values, d.chg.values)
    out.append(f"| {lo}-{hi} | {len(d)} | {a[0]:+.0f} | {a[1]:+.2f} | {b[0]:+.0f} | {b[1]:+.2f} |")
# Q2 tme windows: entry close of day -4, exit close of last day
rows = []
for p, g in px.groupby(px.index.to_period("M")):
    if len(g) < 6 or p == px.index[-1].to_period("M"): continue
    ent, ex = g.index[-4], g.index[-1]
    rows.append((ex, g.iloc[-1] / g.iloc[-4] - 1, tpd.loc[ent], tpd.loc[ent] - tpd.shift(21).loc[ent]))
W = pd.DataFrame(rows, columns=["d", "r", "lvl", "chg"]).set_index("d").dropna()
out += ["", "## Q2 tme window (day -4 close -> last day close), split at the half's median", "| half | split | high: mean bp (n) | low: mean bp (n) | diff t |", "|---|---|---|---|---|"]
for lo, hi in (("2003", "2014"), ("2015", "2026")):
    d = W.loc[lo:hi]
    for k in ("lvl", "chg"):
        h = d.r[d[k] > d[k].median()]; l = d.r[d[k] <= d[k].median()]
        tdf = (h.mean() - l.mean()) / np.sqrt(h.var() / len(h) + l.var() / len(l))
        out.append(f"| {lo}-{hi} | {k} | {h.mean()*1e4:+.0f} ({len(h)}) | {l.mean()*1e4:+.0f} ({len(l)}) | {tdf:+.2f} |")
open(__file__.replace(".py", ".md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
