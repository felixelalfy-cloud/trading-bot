"""17 Dec 2026 (run M): MRD's RSI path on NEVER-USED history: US market (Ken French daily Mkt-RF + RF, 1927-1998; data_kf/).
Index level rebuilt from total returns. Signal at the close: RSI2 < 20 AND level > SMA200 -> next-day excess return vs all other days.
(The IBS path needs high/low - not in this data.) Blocks 1927-46 / 1947-72 / 1973-98. Also lag-1 autocorrelation (MRD alarm: > +0.10 bad)."""
import os, numpy as np, pandas as pd
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_kf")
d = pd.read_csv(os.path.join(H, "F-F_Research_Data_Factors_daily.csv"), header=None, names=["d", "m", "s", "h", "rf"], dtype=str)
d = d[d.d.str.strip().str.fullmatch(r"\d{8}")]
r = pd.Series((pd.to_numeric(d.m).values + pd.to_numeric(d.rf).values) / 100, index=pd.to_datetime(d.d.str.strip()))
ex = pd.Series(pd.to_numeric(d.m).values / 100, index=r.index)
lvl = (1 + r).cumprod(); dl = lvl.diff()
up = dl.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=0.5).mean(); rsi = 100 - 100 / (1 + up / dn)
sig = (rsi < 20) & (lvl > lvl.rolling(200).mean())
nxt = ex.shift(-1)
rows = []
for p, a, b in (("1927-46", "1927", "1946"), ("1947-72", "1947", "1972"), ("1973-98", "1973", "1998"), ("1999-2026 (known)", "1999", "2026")):
    s, n = sig[a:b], nxt[a:b]; e, o = n[s], n[~s]
    t = (e.mean() - o.mean()) / np.sqrt(e.var() / len(e) + o.var() / len(o))
    rows.append(dict(period=p, signals=len(e), sig_bp=round(e.mean() * 1e4, 1), other_bp=round(o.mean() * 1e4, 1), hit=round((e > 0).mean(), 2),
                     t=round(t, 2), autocorr=round(ex[a:b].autocorr(), 3)))
t = pd.DataFrame(rows)
open(__file__.replace(".py", ".md"), "w").write("# MRD RSI path on the US market 1927-2026 (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + t.to_markdown(index=False) + "\n")
print(t.to_string())
# 17 Dec run M (M23): does the scorecard alarm (trailing 252d lag-1 autocorr, known at the close) switch the signal off in time?
ac = ex.rolling(252).apply(lambda x: pd.Series(x).autocorr(), raw=True)
rows2 = []
for thr in (0.10, 0.0):
    g = sig & (ac < thr)
    for p, a, b in (("1927-46", "1927", "1946"), ("1947-72", "1947", "1972"), ("1973-98", "1973", "1998"), ("1999-2026", "1999", "2026")):
        s, n = g[a:b], nxt[a:b]; e, o = n[s], n[~sig[a:b]]
        tt = (e.mean() - o.mean()) / np.sqrt(e.var() / max(len(e), 2) + o.var() / len(o)) if len(e) > 5 else np.nan
        rows2.append(dict(alarm=f"trade only if autocorr < {thr:+.2f}", period=p, signals_kept=len(e), of=int(sig[a:b].sum()),
                          sig_bp=round(e.mean() * 1e4, 1) if len(e) else None, t_vs_nonsignal=round(tt, 2), sum_pct=round(e.sum() * 100, 1)))
t2 = pd.DataFrame(rows2)
open(__file__.replace(".py", ".md"), "a").write("\n## With the autocorrelation alarm (M23)\n\n" + t2.to_markdown(index=False) + "\n")
print(t2.to_string())
