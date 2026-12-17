"""17 Dec 2026 (run M): NEW data ECB CISS (Composite Indicator of Systemic Stress, daily; euro area 1980+ and US series;
data-api.ecb.europa.eu). Pre-registered switch: hold the index ETF unless (CISS > its trailing 756-day 80th percentile AND CISS above
its value 21 days ago), using yesterday's CISS (1-day lag); out = cash at 0. 0.03%/side per switch. EA CISS -> EZU, SPY; US CISS -> SPY, QQQ.
Halves 2001-13 / 2014-26 (EZU from 2001). Pass = Sharpe gain >= +0.10 in both halves AND max DD not worse.
Caveat: CISS uses recursive normalization; small revision risk -> a pass would need a real-time check."""
import os, io, sys, urllib.request, numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import yfdl
H = os.path.dirname(os.path.abspath(__file__))
def ciss(area):
    u = f"https://data-api.ecb.europa.eu/service/data/CISS/D.{area}.Z0Z.4F.EC.SS_CIN.IDX?format=csvdata"
    d = pd.read_csv(io.BytesIO(urllib.request.urlopen(u, timeout=60).read()), usecols=["TIME_PERIOD", "OBS_VALUE"])
    return d.set_index(pd.to_datetime(d.TIME_PERIOD)).OBS_VALUE
S = {"EA": ciss("U2"), "US": ciss("US")}
pd.concat(S, axis=1).to_csv(os.path.join(H, "ecb_ciss.csv"))
px = yfdl.close(["EZU", "SPY", "QQQ"], start="1998-01-01")
def stats(r):
    r = r.dropna(); eq = (1 + r).cumprod()
    return r.mean() / r.std() * np.sqrt(252), (eq / eq.cummax() - 1).min() * 100, ((eq.iloc[-1]) ** (252 / len(r)) - 1) * 100
rows = []
for area, syms in (("EA", ["EZU", "SPY"]), ("US", ["SPY", "QQQ"])):
    c = S[area]
    hi = (c > c.rolling(756, min_periods=500).quantile(0.8)) & (c > c.shift(21))
    for s in syms:
        r = px[s].pct_change()
        sig = (~hi).astype(float).reindex(r.index, method="ffill").shift(1)   # yesterday's CISS -> today's position
        strat = r * sig - sig.diff().abs().fillna(0) * 0.0003
        for p, a, b in (("2001-13", "2001", "2013"), ("2014-26", "2014", "2026")):
            bh = stats(r[a:b]); st = stats(strat[a:b])
            rows.append(dict(ciss=area, etf=s, period=p, bh_sharpe=round(bh[0], 2), sw_sharpe=round(st[0], 2), bh_dd=round(bh[1], 1), sw_dd=round(st[1], 1),
                             bh_cagr=round(bh[2], 1), sw_cagr=round(st[2], 1), out_pct=round((1 - sig[a:b].mean()) * 100, 0)))
o = pd.DataFrame(rows)
with open(os.path.join(H, "m3_ciss.md"), "w") as f:
    f.write("# ECB CISS stress switch (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + o.to_markdown(index=False)
            + f"\n\nCISS now: EA {S['EA'].iloc[-1]:.3f} ({S['EA'].index[-1]:%d %b %Y}), US {S['US'].iloc[-1]:.3f}\n")
print(o.to_string())
