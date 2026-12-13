"""Option D: monthly (live rule) vs weekly / bi-weekly decisions (13 Dec 2026, run G). Same rule, band 10 pts, 1.40 EUR per
ticket on 1,000 EUR + 0.05% spread (tools/optd_shadow.run logic). Question: does a faster re-check after vol spikes help
enough to pay the extra tickets? Keep monthly unless better in BOTH 2006-15 and 2016-26."""
import sys, os, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import optd_shadow as o
from lib import stats
px = yf.download(["QQQ", "TLT", "GLD", "SHY"], start="2004-06-01", auto_adjust=True, progress=False)["Close"].dropna()
def weights_at(px, dates):
    R = px.pct_change(); vol = R["QQQ"].rolling(21).std() * np.sqrt(252); mom = px / px.shift(126) - 1; rows = {}
    for d in dates:
        if pd.isna(vol.loc[d]): continue
        q = min(1.0, 0.15 / vol.loc[d]); w = {"QQQ": 0.5 * q, "TLT": 0.0, "GLD": 0.0, "SHY": 0.5 * (1 - q)}
        m = mom.loc[d, ["TLT", "GLD"]].dropna(); m = m[m > 0]
        if len(m): w[m.idxmax()] += 0.5
        else: w["SHY"] += 0.5
        rows[d] = w
    return pd.DataFrame(rows).T
idx = px.index
def last_of(rule): return [idx[idx <= d][-1] for d in px.resample(rule).last().index if idx[idx <= d].size]
res = []
for nm, rule in [("monthly (live)", "ME"), ("every 2 weeks", "2W-FRI"), ("weekly", "W-FRI")]:
    o.weights = (lambda r: (lambda p: weights_at(p, last_of(r))))(rule)
    r, W, q = o.run(px, start="2005-07-01")
    for lo, hi in [("2006", "2015"), ("2016", "2026")]:
        x = r.loc[lo:hi]; res.append(dict(variant=nm, period=f"{lo}-{hi}", **stats(x)))
D = pd.DataFrame(res)
md = ["# Option D decision frequency (13 Dec 2026, run G)", "", "1,000 EUR, 1.40 EUR/ticket, band 10 pts.", "", D.to_markdown(index=False)]
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "m7_optd_freq.md"), "w").write("\n".join(md) + "\n"); print("\n".join(md))
