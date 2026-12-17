"""17 Dec 2026 (run M): tme size tilt by index-extension size. Mechanism: the month-end duration extension of Treasury indexes is
largest in quarterly REFUNDING months (Feb/May/Aug/Nov: new 10y/30y bonds enter the index) and in quarter-end months? Pre-registered:
refunding months vs other months, window = day -4 close -> last day close (live tme window). TLT 2003-14 / 2015-26, 30y yield
(^TYX) 1986-2002 (never used for the rule). Pass for a 'double size in refunding months' tilt = refunding mean > other mean with
diff t >= 2 in at least 2 of 3 periods and same sign in all 3."""
import numpy as np, pandas as pd, yfinance as yf
d = yf.download(["TLT", "^TYX"], start="1985-01-01", auto_adjust=True, progress=False, threads=False)["Close"]
def windows(s, yld=False):
    rows = []
    for p, g in s.dropna().groupby(s.dropna().index.to_period("M")):
        if len(g) < 6 or p >= pd.Timestamp.now().to_period("M"): continue
        rows.append((p, -(g.iloc[-1] - g.iloc[-4]) / 100 if yld else g.iloc[-1] / g.iloc[-4] - 1))
    return pd.DataFrame(rows, columns=["p", "r"]).set_index("p").r
T = windows(d["TLT"]); Y = windows(d["^TYX"], yld=True)
out = ["# tme in refunding months (17 Dec 2026, run M)", "", __doc__.split("\n", 1)[1], "",
       "| series | period | refunding mean (n) | hit | other mean (n) | hit | diff t |", "|---|---|---|---|---|---|---|"]
for name, s, unit, a, b in (("TLT %", T, 100, 2003, 2014), ("TLT %", T, 100, 2015, 2026), ("-30y yield bp", Y, 1e4, 1986, 2002)):
    x = s[(s.index.year >= a) & (s.index.year <= b)]
    rf = x[x.index.month.isin([2, 5, 8, 11])]; ot = x[~x.index.month.isin([2, 5, 8, 11])]
    t = (rf.mean() - ot.mean()) / np.sqrt(rf.var() / len(rf) + ot.var() / len(ot))
    out.append(f"| {name} | {a}-{b} | {rf.mean()*unit:+.2f} ({len(rf)}) | {(rf>0).mean():.0%} | {ot.mean()*unit:+.2f} ({len(ot)}) | {(ot>0).mean():.0%} | {t:+.2f} |")
open(__file__.replace(".py", ".md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
