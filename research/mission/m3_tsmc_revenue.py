"""17 Dec 2026 (run J): TSMC publishes monthly revenue around the 10th (Taiwan, before the US open). Chip-demand news flow idea:
are SMH (and SOXX/QQQ) returns different on calendar days 8-12 of each month vs other days? Also relative SMH - QQQ.
Daily close-to-close, halves 2005-15 / 2016-26. Calendar proxy (exact release dates not free)."""
import numpy as np, pandas as pd, yfinance as yf
px = yf.download(["SMH", "QQQ", "TSM"], start="2004-12-01", auto_adjust=True, progress=False, threads=False)["Close"]
R = px.pct_change().dropna(); R["SMH-QQQ"] = R.SMH - R.QQQ
dom = R.index.day; win = (dom >= 8) & (dom <= 12)
out = ["# TSMC monthly-revenue window (days 8-12) (17 Dec 2026, run J)", "", "| series | half | in-window bp/day (n) | other bp/day | diff t |", "|---|---|---|---|---|"]
for c in ["SMH", "TSM", "SMH-QQQ"]:
    for lo, hi in (("2005", "2015"), ("2016", "2026")):
        x = R[c].loc[lo:hi]; w = win[(R.index >= lo) & (R.index <= hi + "-12-31")]
        a, b = x[w], x[~w]; t = (a.mean() - b.mean()) / np.sqrt(a.var() / len(a) + b.var() / len(b))
        out.append(f"| {c} | {lo}-{hi} | {a.mean()*1e4:+.1f} ({len(a)}) | {b.mean()*1e4:+.1f} | {t:+.2f} |")
open(__file__.replace(".py", ".md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
