"""17 Dec 2026 (run J): yen carry-unwind shocks (USDJPY 5-day drop, z < -2 vs 1y of 5d moves, de-clustered 20d) -> next 5/20d
QQQ/SPY/SMH. Idea: forced de-leveraging (Aug 2024 style) overshoots -> buy. Also the MRD dip-buy edge on days inside a yen shock.
Data yfinance JPY=X (2003+), 1-day lag (FX closes ~17:00 NY; use previous day). Halves 2004-14 / 2015-26."""
import numpy as np, pandas as pd, yfinance as yf
d = yf.download(["JPY=X", "QQQ", "SPY", "SMH"], start="2003-01-01", auto_adjust=True, progress=False, threads=False)["Close"].ffill()
fx = d["JPY=X"]; r5 = np.log(fx).diff(5); z = (r5 - r5.rolling(252).mean()) / r5.rolling(252).std()
zl = z.shift(1)
ev, last = [], None
for t in zl.index[zl < -2]:
    if last is None or (t - last).days > 30: ev.append(t); last = t
out = ["# Yen carry-unwind shocks -> equities (17 Dec 2026, run J)", "", f"{len(ev)} events (z<-2, 30-day de-cluster) 2004-2026. Excess = event"
       " forward return minus the asset's average forward return in that half.", "",
       "| asset | half | n | 5d excess | t | 20d excess | t |", "|---|---|---|---|---|---|---|"]
for a in ["QQQ", "SPY", "SMH"]:
    for lo, hi in (("2004", "2014"), ("2015", "2026")):
        p = d[a].loc[lo:hi]; row = [a, f"{lo}-{hi}"]
        es = [t for t in ev if lo <= str(t.year) <= hi]
        row.append(str(len(es)))
        for h in (5, 20):
            f = (p.shift(-h) / p - 1); base = f.mean()
            x = f.reindex(es).dropna() - base
            row += [f"{x.mean()*100:+.2f}%", f"{x.mean()/(x.std()/np.sqrt(len(x))):+.2f}" if len(x) > 2 else "-"]
        out.append("| " + " | ".join(row) + " |")
out += ["", "Recent events: " + ", ".join(f"{t:%Y-%m-%d}" for t in ev[-6:])]
open(__file__.replace(".py", ".md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
