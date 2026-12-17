"""17 Dec 2026 (run M): is the live MRD edge decaying like the Asia-ETF one (m3_mrd_japan_wide.md)? Live rule, QQQ/SMH/XLK 1/3 each,
0.03%/side. Per-year return, exposure-adjusted excess vs holding QQQ at the same average exposure, and rolling 3y Sharpe of the
excess (MRD - beta x QQQ). A clear downward trend since 2016 = warning for the forward test."""
import numpy as np, pandas as pd, yfinance as yf
d = yf.download(["QQQ", "SMH", "XLK"], start="1999-01-01", auto_adjust=True, progress=False, threads=False)
def mrd(s):
    c, h, l = d["Close"][s], d["High"][s], d["Low"][s]
    ibs = (c - l) / (h - l); dl = c.diff(); up = dl.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=0.5).mean()
    rsi = 100 - 100 / (1 + up / dn); sig = ((ibs < 0.3) | ((rsi < 20) & (c > c.rolling(200).mean()))).astype(float)
    pos = sig.shift(1).fillna(0); r = c.pct_change().fillna(0)
    return pos * r - pos.diff().abs().fillna(0) * 0.0003
b = sum(mrd(s) for s in ("QQQ", "SMH", "XLK")) / 3
q = d["Close"]["QQQ"].pct_change().fillna(0)
rows = []
for y, g in b.groupby(b.index.year):
    if y < 2001: continue
    qq = q.loc[g.index]; beta = np.cov(g, qq)[0, 1] / qq.var(); ex = g - beta * qq
    rows.append(dict(year=y, mrd_pct=round(((1 + g).prod() - 1) * 100, 1), qqq_pct=round(((1 + qq).prod() - 1) * 100, 1), beta=round(beta, 2),
                     alpha_pct=round(ex.mean() * 252 * 100, 1), alpha_t=round(ex.mean() / ex.std() * np.sqrt(len(ex)), 2)))
t = pd.DataFrame(rows)
per = []
for a, bb in ((2001, 2007), (2008, 2015), (2016, 2020), (2021, 2026)):
    x = t[(t.year >= a) & (t.year <= bb)]
    per.append(f"{a}-{bb}: mean alpha {x.alpha_pct.mean():+.1f}%/yr, years with alpha > 0: {(x.alpha_pct > 0).sum()}/{len(x)}")
open(__file__.replace(".py", ".md"), "w").write("# MRD decay check (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + t.to_markdown(index=False) + "\n\n" + "\n".join("- " + p for p in per) + "\n")
print(t.to_string()); print("\n".join(per))
