"""17 Dec 2026 (run M): robustness of m3_mrd_japan.md (MRD on EWJ Sharpe 1.19 / 0.83). (a) Costs 0.03 / 0.05 / 0.10 %/side.
(b) Same rule on 12 other country / region ETFs (is EWJ a lone winner = luck?). (c) Add EWJ as a 4th MRD leg (1/4 each instead of 1/3)
next to QQQ/SMH/XLK: portfolio Sharpe 2000-07 / 2008-15 / 2016-26."""
import numpy as np, pandas as pd, yfinance as yf
U = ["EWJ", "DXJ", "EWA", "EWH", "EWS", "EWT", "EWY", "EWG", "EWU", "EWC", "EWZ", "EFA", "EEM", "QQQ", "SMH", "XLK"]
d = yf.download(U, start="1999-01-01", auto_adjust=True, progress=False, threads=False)
def mrd(s, cost=0.0003):
    c, h, l = d["Close"][s].dropna(), d["High"][s].dropna(), d["Low"][s].dropna()
    ibs = (c - l) / (h - l); dl = c.diff(); up = dl.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=0.5).mean()
    rsi = 100 - 100 / (1 + up / dn); sig = ((ibs < 0.3) | ((rsi < 20) & (c > c.rolling(200).mean()))).astype(float)
    pos = sig.shift(1).fillna(0); r = c.pct_change().fillna(0)
    return pos * r - pos.diff().abs().fillna(0) * cost
def sh(x): return round(x.mean() / x.std() * np.sqrt(252), 2) if len(x) > 100 else None
out = ["# MRD on EWJ - robustness (17 Dec 2026, run M)", "", __doc__.split("\n", 1)[1], "", "## (a) EWJ by cost", "", "| cost/side | 2000-07 | 2008-15 | 2016-26 |", "|---|---|---|---|"]
for cst in (0.0003, 0.0005, 0.001):
    r = mrd("EWJ", cst); out.append(f"| {cst*100:.2f}% | {sh(r['2000':'2007'])} | {sh(r['2008':'2015'])} | {sh(r['2016':'2026'])} |")
out += ["", "## (b) other ETFs, 0.03%/side (Sharpe)", "", "| ETF | 2000-07 | 2008-15 | 2016-26 |", "|---|---|---|---|"]
for s in U[:13]:
    r = mrd(s); out.append(f"| {s} | {sh(r['2000':'2007'])} | {sh(r['2008':'2015'])} | {sh(r['2016':'2026'])} |")
base = sum(mrd(s) for s in ("QQQ", "SMH", "XLK")) / 3; plus = (sum(mrd(s) for s in ("QQQ", "SMH", "XLK")) + mrd("EWJ")) / 4
out += ["", "## (c) live MRD (1/3 each) vs + EWJ (1/4 each)", "", "| book | 2000-07 | 2008-15 | 2016-26 |", "|---|---|---|---|",
        f"| QQQ/SMH/XLK | {sh(base['2000':'2007'])} | {sh(base['2008':'2015'])} | {sh(base['2016':'2026'])} |",
        f"| + EWJ | {sh(plus['2000':'2007'])} | {sh(plus['2008':'2015'])} | {sh(plus['2016':'2026'])} |"]
open(__file__.replace(".py", ".md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
# (d) pre-registered mechanism basket: ALL Asia-Pacific single-country iShares with history (EWJ EWA EWH EWS EWT EWY), equal weight
out2 = ["", "## (d) Asia-Pacific basket (EWJ EWA EWH EWS EWT EWY, 1/6 each) as MRD sleeve", "", "| cost/side | 2000-07 | 2008-15 | 2016-26 | t 2016-26 | corr to live MRD 2016-26 |", "|---|---|---|---|---|---|"]
for cst in (0.0003, 0.0005):
    ap = sum(mrd(s, cst) for s in ("EWJ", "EWA", "EWH", "EWS", "EWT", "EWY")) / 6
    x = ap["2016":"2026"]
    out2.append(f"| {cst*100:.2f}% | {sh(ap['2000':'2007'])} | {sh(ap['2008':'2015'])} | {sh(x)} | {x.mean()/x.std()*np.sqrt(len(x)):.2f} | {np.corrcoef(x, base['2016':'2026'].reindex(x.index).fillna(0))[0,1]:.2f} |")
ap = sum(mrd(s) for s in ("EWJ", "EWA", "EWH", "EWS", "EWT", "EWY")) / 6
for w in (0.5, 1.0):
    comb = base + w * ap
    out2.append(f"\nlive MRD + {w:.1f} x AP basket (gross +{w:.1f} x ~0.3 avg): Sharpe {sh(comb['2000':'2007'])} / {sh(comb['2008':'2015'])} / {sh(comb['2016':'2026'])} vs {sh(base['2000':'2007'])} / {sh(base['2008':'2015'])} / {sh(base['2016':'2026'])}")
yr = ap.groupby(ap.index.year).sum().mul(100).round(1)
out2.append("\nAP basket per year (% , 0.03%/side): " + ", ".join(f"{y} {v}" for y, v in yr.items()))
open(__file__.replace(".py", ".md"), "a").write("\n".join(out2) + "\n"); print("\n".join(out2))
