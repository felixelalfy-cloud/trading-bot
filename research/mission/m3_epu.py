"""17 Dec 2026 (run J): NEW data - daily US Economic Policy Uncertainty index (Baker-Bloom-Davis, FRED USEPUINDXD, news-based,
1985+). Idea: policy-fear spikes carry a risk premium -> buy after spikes (like VIX), or fear rising = sell.
Signal: z = (EPU 21d mean - 252d mean) / 252d sd, 1-day lag. Next 21d return of SPY/QQQ/TLT/GLD, non-overlapping monthly samples
(t from every 21st day). Halves: 1994-2009 / 2010-2026. Also: MRD dip-buy edge on high-EPU days vs others."""
import io, urllib.request, numpy as np, pandas as pd, yfinance as yf
t = urllib.request.urlopen("https://fred.stlouisfed.org/graph/fredgraph.csv?id=USEPUINDXD", timeout=60).read().decode()
e = pd.to_numeric(pd.read_csv(io.StringIO(t), index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna()
m21 = e.rolling(21).mean(); z = ((m21 - m21.rolling(252).mean()) / m21.rolling(252).std())
px = yf.download(["SPY", "QQQ", "TLT", "GLD"], start="1993-01-01", auto_adjust=True, progress=False, threads=False)["Close"]
zz = z.reindex(px.index, method="ffill").shift(1)
fwd = px.shift(-21) / px - 1
out = ["# Economic Policy Uncertainty -> next 21d (17 Dec 2026, run J)", "", f"EPU data to {e.index[-1]:%Y-%m-%d}; now z = {z.dropna().iloc[-1]:+.2f}.", "",
       "| asset | half | n | beta (bp per z) | t | top-20% z mean 21d | rest | diff t |", "|---|---|---|---|---|---|---|---|"]
for a in ["SPY", "QQQ", "TLT", "GLD"]:
    for lo, hi in (("1994", "2009"), ("2010", "2026")):
        d = pd.DataFrame({"z": zz, "f": fwd[a]}).loc[lo:hi].dropna().iloc[::21]
        if len(d) < 40: continue
        zs = (d.z - d.z.mean()) / d.z.std(); b = np.polyfit(zs, d.f, 1)[0]; res = d.f - (b * zs + d.f.mean())
        tb = b / (res.std() / np.sqrt(len(d)))
        q = d.z >= d.z.quantile(0.8); x, y = d.f[q], d.f[~q]
        td = (x.mean() - y.mean()) / np.sqrt(x.var() / len(x) + y.var() / len(y))
        out.append(f"| {a} | {lo}-{hi} | {len(d)} | {b*1e4:+.0f} | {tb:+.2f} | {x.mean()*100:+.2f}% | {y.mean()*100:+.2f}% | {td:+.2f} |")
open(__file__.replace(".py", ".md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
