"""17 Dec 2026 (run J): the first tme paper window is the year-end one (28-31 Dec 2026). Are December windows different
(year-end balance-sheet limits, thin holiday trading, Jan index extension is the largest of the year)? TLT 2003-2026 and
30y yield (^TYX, 1986-2002) windows: day -4 close -> last day close, December vs other months."""
import numpy as np, pandas as pd, yfinance as yf
d = yf.download(["TLT", "^TYX"], start="1985-01-01", auto_adjust=True, progress=False, threads=False)["Close"]
def windows(s, sign=1):
    rows = []
    for p, g in s.dropna().groupby(s.dropna().index.to_period("M")):
        if len(g) < 6 or p >= pd.Timestamp.now().to_period("M"): continue
        rows.append((p, sign * (g.iloc[-1] / g.iloc[-4] - 1) if sign == 1 else -(g.iloc[-1] - g.iloc[-4]) / 100))
    return pd.DataFrame(rows, columns=["p", "r"]).set_index("p").r
out = ["# tme in December vs other months (17 Dec 2026, run J)", "", "| series | period | Dec mean (n) | Dec hit | other mean (n) | other hit | diff t |", "|---|---|---|---|---|---|---|"]
T = windows(d["TLT"]); Y = windows(d["^TYX"], sign=-1)   # yield: falling yield = bond gain; in yield points (x1e4 = bp)
for name, s, unit, per in (("TLT %", T, 100, ("2003", "2014")), ("TLT %", T, 100, ("2015", "2026")), ("-30y yield bp", Y, 1e4, ("1986", "2002"))):
    x = s[(s.index.year >= int(per[0])) & (s.index.year <= int(per[1]))]
    dec, oth = x[x.index.month == 12], x[x.index.month != 12]
    t = (dec.mean() - oth.mean()) / np.sqrt(dec.var() / len(dec) + oth.var() / len(oth))
    out.append(f"| {name} | {per[0]}-{per[1]} | {dec.mean()*unit:+.2f} ({len(dec)}) | {(dec>0).mean():.0%} | {oth.mean()*unit:+.2f} ({len(oth)}) | {(oth>0).mean():.0%} | {t:+.2f} |")
out += ["", "December TLT windows: " + ", ".join(f"{p.year}: {v*100:+.2f}%" for p, v in T[T.index.month == 12].items())]
open(__file__.replace(".py", ".md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
