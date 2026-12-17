"""17 Dec 2026 (run M): MRD entry quality by stress (ECB CISS, US and EA series, ecb_ciss.csv). Live MRD entry = IBS < 0.3 OR
(RSI2 < 20 AND close > SMA200) on QQQ/SMH/XLK, next-day close-to-close return. Split entries by yesterday's CISS above / below its
trailing 252-day median. Halves 2000-12 / 2013-26, Welch t of (high - low). Same 'watch' family as VVIX / COR1M (m3_cboe_new.md)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import numpy as np, pandas as pd, yfinance as yf
H = os.path.dirname(os.path.abspath(__file__))
C = pd.read_csv(os.path.join(H, "ecb_ciss.csv"), index_col=0, parse_dates=True)
d = yf.download(["QQQ", "SMH", "XLK"], start="1999-01-01", auto_adjust=True, progress=False, threads=False)
rows = []
for area in ("US", "EA"):
    c = C[area].dropna(); hi = (c > c.rolling(252).median()).shift(1)
    for s in ("QQQ", "SMH", "XLK"):
        cl, h, l = d["Close"][s], d["High"][s], d["Low"][s]
        ibs = (cl - l) / (h - l); dl = cl.diff(); up = dl.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=0.5).mean()
        rsi = 100 - 100 / (1 + up / dn); ent = (ibs < 0.3) | ((rsi < 20) & (cl > cl.rolling(200).mean()))
        nxt = cl.pct_change().shift(-1) / (cl.pct_change().rolling(21).std())   # RISK-ADJUSTED: next-day return in units of 21d daily vol
        df = pd.DataFrame({"e": ent, "n": nxt, "hi": hi.reindex(cl.index, method="ffill")}).dropna()
        df = df[df.e]
        for p, a, b in (("2000-12", "2000", "2012"), ("2013-26", "2013", "2026")):
            x = df[a:b]; H1 = x.n[x.hi == 1]; L = x.n[x.hi == 0]
            t = (H1.mean() - L.mean()) / np.sqrt(H1.var() / len(H1) + L.var() / len(L))
            rows.append(dict(ciss=area, sym=s, period=p, n_hi=len(H1), hi_bp=round(H1.mean() * 1e4, 1), n_lo=len(L), lo_bp=round(L.mean() * 1e4, 1), t=round(t, 2)))
r = pd.DataFrame(rows)
open(os.path.join(H, "m3_mrd_ciss_riskadj.md"), "w").write("# MRD entries by CISS stress, RISK-ADJUSTED (next-day return / 21d vol; hi_bp = 1e-4 vol units)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + r.to_markdown(index=False) + "\n")
print(r.to_string())
