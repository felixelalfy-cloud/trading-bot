"""17 Dec 2026 (run M): MRD RSI path on 49 US industries (Ken French daily value-weighted, 1927-2026; file not committed (21 MB):
mba.tuck.dartmouth.edu/.../49_Industry_Portfolios_daily_CSV.zip -> /tmp/claude-0/kf/). Signal per industry: RSI2 < 20 AND level > SMA200,
next-day return minus that industry's mean. Gate: the industry's own trailing 252d lag-1 autocorr < 0 (known at the close).
Question: does the autocorr gate separate good from bad dip signals across industries and eras? If yes in 1927-98 AND 1999-2026, an
'MRD on sector ETFs only when autocorr < 0' sleeve is worth a full test. Pooled t with day-clustering (mean per day first)."""
import os, numpy as np, pandas as pd
f = "/tmp/claude-0/kf/49_Industry_Portfolios_Daily.csv"
lines = open(f).read().splitlines()
st = next(i for i, l in enumerate(lines) if l.startswith(",Agric")); en = next(i for i in range(st + 1, len(lines)) if not lines[i].strip()[:1].isdigit())
from io import StringIO
d = pd.read_csv(StringIO("\n".join(lines[st:en])), index_col=0)
d.index = pd.to_datetime(d.index.astype(str).str.strip()); d = d.apply(pd.to_numeric, errors="coerce").where(lambda x: x > -99) / 100
res = []
for c in d.columns:
    r = d[c].dropna()
    if len(r) < 2000: continue
    lvl = (1 + r).cumprod(); dl = lvl.diff()
    up = dl.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=0.5).mean(); rsi = 100 - 100 / (1 + up / dn)
    sig = (rsi < 20) & (lvl > lvl.rolling(200).mean())
    ac = r.rolling(252).corr(r.shift(1))
    nxt = r.shift(-1) - r.rolling(252).mean()
    df = pd.DataFrame({"n": nxt, "ac": ac})[sig].dropna(); df["ind"] = c; res.append(df)
R = pd.concat(res).sort_index()
rows = []
for p, a, b in (("1927-62", "1927", "1962"), ("1963-98", "1963", "1998"), ("1999-2026", "1999", "2026")):
    x = R.loc[a:b]
    for lab, m in (("all", x.ac == x.ac), ("ac<0", x.ac < 0), ("ac>=0", x.ac >= 0)):
        y = x[m].groupby(level=0).n.mean()             # cluster by day
        rows.append(dict(period=p, subset=lab, signals=int(m.sum()), days=len(y), mean_bp=round(y.mean() * 1e4, 1), t_daycluster=round(y.mean() / y.std() * np.sqrt(len(y)), 2)))
t = pd.DataFrame(rows)
open(__file__.replace(".py", ".md"), "w").write("# MRD RSI path on 49 industries, autocorr gate (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + t.to_markdown(index=False) + "\n")
print(t.to_string())
