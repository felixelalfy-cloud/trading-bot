"""17 Dec 2026 (run J): NEW data - real-time Sahm recession indicator (FRED SAHMREALTIME, built from first-release unemployment,
so no look-ahead). Rule: at month-end hold the S&P 500 (^GSPC price + 0) unless Sahm >= threshold (then cash, T-bill ~0 here, so
cash return understated), 1-month publication lag. Halves 1960-1992 / 1993-2026; thresholds 0.3 / 0.5. Also QQQ 2000-26 and inside option D idea."""
import io, urllib.request, numpy as np, pandas as pd, yfinance as yf
t = urllib.request.urlopen("https://fred.stlouisfed.org/graph/fredgraph.csv?id=SAHMREALTIME", timeout=60).read().decode()
s = pd.to_numeric(pd.read_csv(io.StringIO(t), index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna()
s.index = s.index.to_period("M") + 1              # month m value known in month m+1 (released first Friday)
px = yf.download(["^GSPC", "QQQ"], start="1959-01-01", auto_adjust=True, progress=False, threads=False)["Close"]
mc = px.groupby(px.index.to_period("M")).last(); mr = mc.pct_change().shift(-1)   # next month return from month-end
sig = s.reindex(mr.index)                         # signal available at month-end of month m (value of m-1)
out = ["# Real-time Sahm rule -> stocks (17 Dec 2026, run J)", "", f"Sahm (real-time) latest {s.iloc[-1]:.2f} ({s.index[-1]-1}).", "",
       "| asset | half | threshold | months out | B&H Sharpe | rule Sharpe | B&H DD | rule DD | B&H CAGR | rule CAGR |", "|---|---|---|---|---|---|---|---|---|---|"]
def st(r):
    eq = (1 + r).cumprod(); return r.mean() / r.std() * np.sqrt(12), ((eq / eq.cummax()) - 1).min(), eq.iloc[-1] ** (12 / len(r)) - 1
for a, halves in (("^GSPC", (("1960", "1992"), ("1993", "2026"))), ("QQQ", (("2000", "2012"), ("2013", "2026")))):
    for lo, hi in halves:
        for th in (0.3, 0.5):
            d = pd.DataFrame({"r": mr[a], "s": sig}).loc[lo:hi].dropna()
            inn = d.s < th; rr = d.r.where(inn, 0) - inn.astype(float).diff().abs().fillna(0) * 0.0014
            b, r_ = st(d.r), st(rr)
            out.append(f"| {a} | {lo}-{hi} | {th} | {(~inn).mean():.0%} | {b[0]:.2f} | {r_[0]:.2f} | {b[1]:.0%} | {r_[1]:.0%} | {b[2]:.1%} | {r_[2]:.1%} |")
open(__file__.replace(".py", ".md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
