"""17 Dec 2026 (run M): MRD's IBS path (IBS < 0.3 at the close -> hold next day) on NEVER-USED S&P 500 index history 1962-1998 (Yahoo ^GSPC,
real high/low from 1962; check: rows with high == low dropped). Next-day return after IBS < 0.3 vs other days, plus lag-1 autocorr.
Blocks 1962-80 / 1981-98 / 1999-2026 (known). Completes M22 (RSI path) for the IBS path."""
import numpy as np, pandas as pd, yfinance as yf
d = yf.download("^GSPC", start="1960-01-01", auto_adjust=False, progress=False)
d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
d = d[d.High > d.Low]
ibs = (d.Close - d.Low) / (d.High - d.Low); r = d.Close.pct_change(); nx = r.shift(-1)
rows = []
for p, a, b in (("1962-80", "1962", "1980"), ("1981-98", "1981", "1998"), ("1999-2026", "1999", "2026")):
    s = (ibs < 0.3)[a:b]; n = nx[a:b]; e, o = n[s].dropna(), n[~s].dropna()
    t = (e.mean() - o.mean()) / np.sqrt(e.var() / len(e) + o.var() / len(o))
    rows.append(dict(period=p, days=len(n), ibs_signals=len(e), sig_bp=round(e.mean() * 1e4, 1), other_bp=round(o.mean() * 1e4, 1), t=round(t, 2), autocorr=round(r[a:b].autocorr(), 3)))
t = pd.DataFrame(rows)
open(__file__.replace(".py", ".md"), "w").write("# MRD IBS path on the S&P 500 1962-2026 (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + t.to_markdown(index=False) + "\n")
print(t.to_string())
