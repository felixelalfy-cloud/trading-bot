"""17 Dec 2026 (run M): MRD RSI path + autocorr regime on NEVER-USED international markets (Ken French daily Europe / Japan / Asia-Pac ex
Japan, 1990-2026, USD excess returns; data_kf/). Same signal as m1_rsi2_1927.py. Split signals by trailing 252d lag-1 autocorr < 0 vs >= 0.
If the regime story is right: signals pay when autocorr < 0, not when >= 0, in every market."""
import os, numpy as np, pandas as pd
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_kf")
def load(f):
    d = pd.read_csv(os.path.join(H, f), header=None, names=["d", "m", "s", "h", "rf"], dtype=str)
    d = d[d.d.str.strip().str.fullmatch(r"\d{8}")]
    x = pd.Series(pd.to_numeric(d.m).values / 100, index=pd.to_datetime(d.d.str.strip())); return x[x > -0.99]
rows = []
for k, f in (("Europe", "Europe_3_Factors_Daily.csv"), ("Japan", "Japan_3_Factors_Daily.csv"), ("AsiaPac", "Asia_Pacific_ex_Japan_3_Factors_Daily.csv")):
    ex = load(f); lvl = (1 + ex).cumprod(); dl = lvl.diff()
    up = dl.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=0.5).mean(); rsi = 100 - 100 / (1 + up / dn)
    sig = (rsi < 20) & (lvl > lvl.rolling(200).mean()); nxt = ex.shift(-1)
    ac = ex.rolling(252).apply(lambda x: pd.Series(x).autocorr(), raw=True)
    for p, a, b in (("1991-2007", "1991", "2007"), ("2008-26", "2008", "2026")):
        s, n, A = sig[a:b], nxt[a:b], ac[a:b]; o = n[~s]
        for lab, m in (("all", s), ("ac<0", s & (A < 0)), ("ac>=0", s & (A >= 0))):
            e = n[m]
            t = (e.mean() - o.mean()) / np.sqrt(e.var() / len(e) + o.var() / len(o)) if len(e) > 5 else np.nan
            rows.append(dict(market=k, period=p, subset=lab, n=len(e), sig_bp=round(e.mean() * 1e4, 1), other_bp=round(o.mean() * 1e4, 1), t=round(t, 2),
                             mean_autocorr=round(ex[a:b].autocorr(), 3)))
t = pd.DataFrame(rows)
open(__file__.replace(".py", ".md"), "w").write("# MRD RSI path + autocorr regime, international (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + t.to_markdown(index=False) + "\n")
print(t.to_string())
