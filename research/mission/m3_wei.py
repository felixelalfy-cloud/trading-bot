"""17 Dec 2026 (run J): NEW data - NY Fed Weekly Economic Index (FRED WEI, weekly, 2008+; published Thursday for the week ending
the prior Saturday). Idea: real-time growth momentum (13-week change) -> next 4 weeks SPY/QQQ/TLT. Signal date = publication
(Thursday after the reference Saturday, ~5 days lag; use +7 days to be safe). Halves 2008-16 / 2017-26. Caveat: WEI is revised a little."""
import io, urllib.request, numpy as np, pandas as pd, yfinance as yf
t = urllib.request.urlopen("https://fred.stlouisfed.org/graph/fredgraph.csv?id=WEI", timeout=60).read().decode()
w = pd.to_numeric(pd.read_csv(io.StringIO(t), index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna()
w.index = w.index + pd.Timedelta(days=7)
px = yf.download(["SPY", "QQQ", "TLT"], start="2007-12-01", auto_adjust=True, progress=False, threads=False)["Close"]
sig = pd.DataFrame({"lvl": w, "chg": w - w.shift(13)}).reindex(px.index, method="ffill")
fwd = px.shift(-20) / px - 1
out = ["# Weekly Economic Index -> next 20 trading days (17 Dec 2026, run J)", "", f"WEI to {w.index[-1]-pd.Timedelta(days=7):%Y-%m-%d}: {w.iloc[-1]:.2f} "
       f"(13w change {w.iloc[-1]-w.iloc[-14]:+.2f}).", "", "| asset | half | signal | n | beta bp/z | t |", "|---|---|---|---|---|---|"]
for a in ["SPY", "QQQ", "TLT"]:
    for lo, hi in (("2008", "2016"), ("2017", "2026")):
        for k in ("lvl", "chg"):
            d = pd.DataFrame({"f": fwd[a], "s": sig[k]}).loc[lo:hi].dropna().iloc[::20]
            zs = (d.s - d.s.mean()) / d.s.std(); b = np.polyfit(zs, d.f, 1)[0]; e = d.f - (b * zs + d.f.mean())
            out.append(f"| {a} | {lo}-{hi} | {k} | {len(d)} | {b*1e4:+.0f} | {b/(e.std()/np.sqrt(len(d))):+.2f} |")
open(__file__.replace(".py", ".md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
