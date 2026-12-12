"""12 Dec 2026 pm (worker): the M4 drawdown band (bootstrap, 21-day blocks) vs the REAL history of the core (MRD + 0.5 ROT).
Back-check found the core at -19.3% max DD over Jul-Dec 2026 (114 days), outside the 6-month band (-15.7%).
How often did the real 2005-26 path have a max DD this deep inside any 63/114/126/252-day window? (Block bootstrap breaks
up long bear phases, so it may understate clustered drawdowns.)"""
import sys, os, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "../../tools"))
import core_shadow as cs
px = yf.download(cs.MRD + cs.ROT, start="2004-01-01", end="2026-12-12", auto_adjust=True, progress=False)
r, _ = cs.run(px["Close"], px["High"], px["Low"], start="2005-07-01")
def win_dd(x, n):
    out = []
    v = x.values
    for i in range(0, len(v) - n, 5):
        eq = np.cumprod(1 + v[i:i + n]); out.append(((eq / np.maximum.accumulate(eq)) - 1).min())
    return np.array(out)
rows = []
for n, band in [(63, -0.125), (114, -0.157), (126, -0.157), (252, -0.197)]:
    for per, a, b in [("2005-26", "2005-07", "2026-06-30"), ("2005-15", "2005-07", "2015")]:
        d = win_dd(r.loc[a:b], n)
        rows.append(dict(window_days=n, period=per, p05=round(np.percentile(d, 5) * 100, 1), p01=round(np.percentile(d, 1) * 100, 1),
                         worst=round(d.min() * 100, 1), band=band * 100, pct_windows_beyond_band=round((d < band).mean() * 100, 1),
                         pct_beyond_19_3=round((d < -0.193).mean() * 100, 1)))
T = pd.DataFrame(rows)
h2 = r.loc["2026-07-01":]; eq = (1 + h2).cumprod()
md = ["# M4 band vs real history (12 Dec 2026 pm, worker)", "", T.to_markdown(index=False), "",
      f"Jul-Dec 2026 core: {(eq.iloc[-1]-1)*100:.1f}%, max DD {((eq/eq.cummax())-1).min()*100:.1f}%"]
open(os.path.join(here, "m4_band_check.md"), "w").write("\n".join(md)); print("\n".join(md))
