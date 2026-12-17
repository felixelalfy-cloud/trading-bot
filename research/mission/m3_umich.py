"""17 Dec 2026 (run J): NEW data - University of Michigan consumer sentiment (FRED UMCSENT, monthly, 1978+). Contrarian idea:
very low sentiment -> higher stock returns over the next 3/6 months. Signal known at month-end (final reading published late in
the month). S&P 500 price (^GSPC) next 3m / 6m, non-overlapping samples; halves 1978-2001 / 2002-2026. Also QQQ 2002-26.
Rule test: hold S&P only when sentiment is below its 5y median? vs buy & hold (Sharpe, monthly, 0.14%/switch IBKR)."""
import io, urllib.request, numpy as np, pandas as pd, yfinance as yf
t = urllib.request.urlopen("https://fred.stlouisfed.org/graph/fredgraph.csv?id=UMCSENT", timeout=60).read().decode()
u = pd.to_numeric(pd.read_csv(io.StringIO(t), index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna()
u.index = u.index.to_period("M")
px = yf.download(["^GSPC", "QQQ"], start="1977-01-01", auto_adjust=True, progress=False, threads=False)["Close"]
mc = px.groupby(px.index.to_period("M")).last()
dev = (u - u.rolling(60).median())          # vs 5y median
out = ["# Michigan consumer sentiment (contrarian) -> stocks (17 Dec 2026, run J)", "", f"data to {u.index[-1]}; now {u.iloc[-1]:.1f} "
       f"(5y median {u.rolling(60).median().iloc[-1]:.1f}).", "", "| asset | half | horizon | n | beta (%/z) | t | low-25% mean | rest | diff t |", "|---|---|---|---|---|---|---|---|---|"]
for a, halves in (("^GSPC", (("1983", "2001"), ("2002", "2026"))), ("QQQ", (("2002", "2013"), ("2014", "2026")))):
    for h in (3, 6):
        f = mc[a].shift(-h) / mc[a] - 1
        D = pd.DataFrame({"f": f, "s": dev}).dropna()
        for lo, hi in halves:
            d = D.loc[lo:hi].iloc[::h]
            zs = (d.s - d.s.mean()) / d.s.std(); b = np.polyfit(zs, d.f, 1)[0]; e = d.f - (b * zs + d.f.mean())
            tb = b / (e.std() / np.sqrt(len(d)))
            q = d.s <= d.s.quantile(0.25); x, y = d.f[q], d.f[~q]
            td = (x.mean() - y.mean()) / np.sqrt(x.var() / len(x) + y.var() / len(y))
            out.append(f"| {a} | {lo}-{hi} | {h}m | {len(d)} | {b*100:+.2f} | {tb:+.2f} | {x.mean()*100:+.1f}% | {y.mean()*100:+.1f}% | {td:+.2f} |")
open(__file__.replace(".py", ".md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
