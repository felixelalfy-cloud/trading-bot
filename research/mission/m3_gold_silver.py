"""17 Dec 2026 (run J): gold/silver ratio (GLD/SLV, 2006+) and copper/gold (CPER from 2011 is short; use HG=F/GC=F futures 2001+)
as growth/risk gauges. 63d change z (1-day lag) -> next 21d QQQ / TLT / GLD, non-overlapping. Halves 2006-15 / 2016-26."""
import numpy as np, pandas as pd, yfinance as yf
d = yf.download(["GLD", "SLV", "HG=F", "GC=F", "QQQ", "TLT"], start="2001-01-01", auto_adjust=True, progress=False, threads=False)["Close"].ffill()
sig = {"gold/silver": np.log(d.GLD / d.SLV), "copper/gold": np.log(d["HG=F"] / d["GC=F"])}
fwd = d[["QQQ", "TLT", "GLD"]].shift(-21) / d[["QQQ", "TLT", "GLD"]] - 1
out = ["# Gold/silver and copper/gold ratios -> next 21d (17 Dec 2026, run J)", "", "| signal | asset | half | n | beta bp/z | t |", "|---|---|---|---|---|---|"]
for k, s in sig.items():
    c = s.diff(63); z = ((c - c.rolling(504).mean()) / c.rolling(504).std()).shift(1)
    for a in ["QQQ", "TLT", "GLD"]:
        for lo, hi in (("2006", "2015"), ("2016", "2026")):
            x = pd.DataFrame({"f": fwd[a], "z": z}).loc[lo:hi].dropna().iloc[::21]
            zs = (x.z - x.z.mean()) / x.z.std(); b = np.polyfit(zs, x.f, 1)[0]; e = x.f - (b * zs + x.f.mean())
            out.append(f"| {k} | {a} | {lo}-{hi} | {len(x)} | {b*1e4:+.0f} | {b/(e.std()/np.sqrt(len(x))):+.2f} |")
open(__file__.replace(".py", ".md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
