"""17 Dec 2026 (run K): does Bitcoin's weekend move (Fri -> Sun UTC close, while US stocks are shut) predict QQQ on Monday
(Mon open -> Mon close, tradable after seeing the weekend; and Mon close -> Tue close, fits the 15:50 engine)? Rule fixed: sign of
BTC Sat+Sun return, and top/bottom quintile. Halves 2015-20 / 2021-26. Pass = |t| >= 2 same sign both halves."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import numpy as np, pandas as pd, yfdl
b = yfdl.close(["BTC-USD"], start="2014-10-01")["BTC-USD"]
q = yfdl.full(["QQQ"], start="2014-10-01")
qo, qc = q["Open"]["QQQ"], q["Close"]["QQQ"]
br = b.pct_change()
rows = []
mons = [d for d in qc.index if d.weekday() == 0]
for d in mons:
    sat, sun = d - pd.Timedelta(days=2), d - pd.Timedelta(days=1)
    if sat not in br.index or sun not in br.index: continue
    wkd = (1 + br[sat]) * (1 + br[sun]) - 1
    i = qc.index.get_loc(d)
    if i + 1 >= len(qc): continue
    rows.append(dict(d=d, btc=wkd, mon_oc=qc.iloc[i] / qo.iloc[i] - 1, tue=qc.iloc[i + 1] / qc.iloc[i] - 1))
r = pd.DataFrame(rows).set_index("d")
out = []
for per, a, z in (("2015-20", "2015", "2020"), ("2021-26", "2021", "2026")):
    s = r[a:z]
    for y in ("mon_oc", "tue"):
        beta = np.polyfit(s.btc, s[y], 1)[0]
        c = np.corrcoef(s.btc, s[y])[0, 1]; t = c * np.sqrt((len(s) - 2) / (1 - c * c))
        qs = pd.qcut(s.btc, 5, labels=False)
        out.append(dict(period=per, target=y, n=len(s), corr=round(c, 3), t=round(t, 2),
                        top_q_bp=round(s[y][qs == 4].mean() * 1e4, 1), bottom_q_bp=round(s[y][qs == 0].mean() * 1e4, 1)))
o = pd.DataFrame(out)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "m3_btc_weekend_qqq.md"), "w") as f:
    f.write("# Bitcoin weekend move -> QQQ Monday (17 Dec 2026, run K)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + o.to_markdown(index=False) + "\n")
print(o.to_string())
