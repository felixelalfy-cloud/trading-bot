"""17 Dec 2026 (run K): auct 'window luck'. Live rule: short long bonds from the close of trading day -5 to the close of the 30y
auction day (returns of days -4..0). Grid: entry day -8..-2 x exit day -1..+1 (TLT close-to-close, short, 0.03%/side per trade).
Per-trade mean (bp) and t, 2006-15 / 2016-26. If the live cell is a lone peak, the edge leans on the exact window."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "..", "tools"))
import numpy as np, pandas as pd, yfdl
c = yfdl.close(["TLT"], start="2003-01-01")["TLT"]; idx = c.index
A = pd.to_datetime(pd.read_csv(os.path.join(H, "auction_dates_30y.csv")).date)
A = [a for a in A if a >= pd.Timestamp("2006-01-01") and a in idx]
rows = []
for e in range(-8, -1):
    for x in (-1, 0, 1):
        tr = []
        for a in A:
            i = idx.get_loc(a)
            if i + e < 0 or i + x >= len(idx): continue
            tr.append((a, -(c.iloc[i + x] / c.iloc[i + e] - 1) - 0.0006))
        s = pd.Series(dict(tr))
        for per, lo, hi in (("2006-15", "2006", "2015"), ("2016-26", "2016", "2026")):
            z = s[lo:hi]
            rows.append(dict(entry=e, exit=x, period=per, n=len(z), mean_bp=round(z.mean() * 1e4, 1), t=round(z.mean() / z.std() * np.sqrt(len(z)), 2)))
o = pd.DataFrame(rows)
pv = o.pivot_table(index=["entry", "exit"], columns="period", values=["mean_bp", "t"])
with open(os.path.join(H, "m3_auct_offset.md"), "w") as f:
    f.write("# auct window luck (17 Dec 2026, run K)\n\n" + __doc__.split("\n", 1)[1] + "\n\nLive = entry -5, exit 0.\n\n" + pv.to_markdown() + "\n")
print(pv.to_string())
