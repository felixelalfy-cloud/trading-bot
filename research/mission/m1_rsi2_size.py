"""17 Dec 2026 (run M): where does the dip effect live - big or small stocks, growth or value? Ken French 6 size/BM portfolios daily VW
(1927-2026; file in /tmp only). MRD RSI path (RSI2 < 20 AND > SMA200), next-day return minus own trailing-year mean, plus own lag-1
autocorr. Blocks 1927-62 / 1963-98 / 1999-2026. Guides the mega-cap basket route (M7): if only BIG portfolios work since 1999, fine."""
import numpy as np, pandas as pd
from io import StringIO
lines = open("/tmp/claude-0/kf/6_Portfolios_2x3_Daily.csv").read().splitlines()
st = next(i for i, l in enumerate(lines) if l.startswith(",SMALL")); en = next(i for i in range(st + 1, len(lines)) if not lines[i].strip()[:1].isdigit())
d = pd.read_csv(StringIO("\n".join(lines[st:en])), index_col=0); d.index = pd.to_datetime(d.index.astype(str).str.strip())
d = d.apply(pd.to_numeric, errors="coerce").where(lambda x: x > -99) / 100
rows = []
for c in d.columns:
    r = d[c].dropna(); lvl = (1 + r).cumprod(); dl = lvl.diff()
    up = dl.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=0.5).mean(); rsi = 100 - 100 / (1 + up / dn)
    sig = (rsi < 20) & (lvl > lvl.rolling(200).mean()); nx = r.shift(-1) - r.rolling(252).mean()
    for p, a, b in (("1927-62", "1927", "1962"), ("1963-98", "1963", "1998"), ("1999-2026", "1999", "2026")):
        e = nx[a:b][sig[a:b]].dropna()
        rows.append(dict(portfolio=c.strip(), period=p, n=len(e), bp=round(e.mean() * 1e4, 1), t=round(e.mean() / e.std() * np.sqrt(len(e)), 2), autocorr=round(r[a:b].autocorr(), 3)))
t = pd.DataFrame(rows)
open(__file__.replace(".py", ".md"), "w").write("# Dip effect by size / value (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + t.to_markdown(index=False) + "\n")
print(t.pivot_table(index="portfolio", columns="period", values=["bp", "t", "autocorr"]).round(2).to_string())
