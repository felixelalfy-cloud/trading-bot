"""17 Dec 2026 (run M): autocorr SIZE rule for MRD (insurance idea from M22-M23). Scale = 1 if trailing 252d lag-1 autocorr of QQQ < 0,
0.5 if 0..+0.10, 0 if > +0.10 (known at the close, applied next day). Live MRD book QQQ/SMH/XLK (autocorr of QQQ for all legs),
0.03%/side. Pre-registered adoption: Sharpe loss <= 0.05 in 2016-26 AND 2008-15, plus the US 1927-98 RSI path check (m1_rsi2_1927.md)
loses at most half as much as unscaled."""
import os, numpy as np, pandas as pd, yfinance as yf
d = yf.download(["QQQ", "SMH", "XLK"], start="1999-01-01", auto_adjust=True, progress=False, threads=False)
q = d["Close"]["QQQ"].pct_change()
ac = q.rolling(252).corr(q.shift(1))
scale = pd.Series(np.where(ac < 0, 1.0, np.where(ac <= 0.10, 0.5, 0.0)), index=ac.index).where(ac.notna(), 1.0).shift(1).fillna(1.0)
def mrd(s, sc=None):
    c, h, l = d["Close"][s], d["High"][s], d["Low"][s]
    ibs = (c - l) / (h - l); dl = c.diff(); up = dl.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=0.5).mean()
    rsi = 100 - 100 / (1 + up / dn); sig = ((ibs < 0.3) | ((rsi < 20) & (c > c.rolling(200).mean()))).astype(float)
    pos = sig.shift(1).fillna(0) * (sc if sc is not None else 1.0); r = c.pct_change().fillna(0)
    return pos * r - pos.diff().abs().fillna(0) * 0.0003
base = sum(mrd(s) for s in ("QQQ", "SMH", "XLK")) / 3; scl = sum(mrd(s, scale) for s in ("QQQ", "SMH", "XLK")) / 3
def st(x):
    eq = (1 + x).cumprod(); return f"{x.mean() / x.std() * np.sqrt(252):.2f} / {(eq.iloc[-1] ** (252 / len(x)) - 1) * 100:.1f}% / {(eq / eq.cummax() - 1).min() * 100:.1f}%"
out = ["# MRD autocorr size rule (17 Dec 2026, run M)", "", __doc__.split("\n", 1)[1], "", "| period | base Sharpe/CAGR/DD | scaled Sharpe/CAGR/DD | avg scale |", "|---|---|---|---|"]
for p, a, b in (("2001-07", "2001", "2007"), ("2008-15", "2008", "2015"), ("2016-26", "2016", "2026")):
    out.append(f"| {p} | {st(base[a:b])} | {st(scl[a:b])} | {scale[a:b].mean():.2f} |")
# 1927-98 check on KF market RSI path
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_kf")
k = pd.read_csv(os.path.join(H, "F-F_Research_Data_Factors_daily.csv"), header=None, names=["d", "m", "s", "h", "rf"], dtype=str)
k = k[k.d.str.strip().str.fullmatch(r"\d{8}")]
ex = pd.Series(pd.to_numeric(k.m).values / 100, index=pd.to_datetime(k.d.str.strip())); r = ex + pd.to_numeric(k.rf).values / 100
lvl = (1 + r).cumprod(); dl = lvl.diff(); up = dl.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=0.5).mean()
rsi = 100 - 100 / (1 + up / dn); sig = (rsi < 20) & (lvl > lvl.rolling(200).mean())
a2 = ex.rolling(252).corr(ex.shift(1)); s2 = pd.Series(np.where(a2 < 0, 1.0, np.where(a2 <= 0.10, 0.5, 0.0)), index=a2.index)
nx = ex.shift(-1)
for p, a, b in (("1927-62", "1927", "1962"), ("1963-98", "1963", "1998")):
    m = sig[a:b]; out.append(f"\nUS market RSI path {p}: unscaled sum {nx[a:b][m].sum()*100:+.1f}%, scaled sum {(nx[a:b][m] * s2[a:b][m]).sum()*100:+.1f}%")
open(__file__.replace(".py", ".md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
