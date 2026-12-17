"""17 Dec 2026 (run M): NEW data ECB euro-area AAA government yield curve (data-api.ecb.europa.eu YC, daily 2004+, 10y and 30y spot).
(a) tme mechanism in euro govt bonds: daily yield change on the last 3 trading days of the month vs other days (index-extension flow
predicts FALLING yields). (b) ECB decision day -1 / day 0 yield change (ecb_dates.csv). Halves 2004-14 / 2015-26, Welch t.
Research only (no tradable euro long-bond route at 1k EUR); confirms or refutes the tme mechanism outside the US."""
import os, io, urllib.request, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
def yc(m):
    u = f"https://data-api.ecb.europa.eu/service/data/YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_{m}?format=csvdata"
    d = pd.read_csv(io.BytesIO(urllib.request.urlopen(u, timeout=60).read()), usecols=["TIME_PERIOD", "OBS_VALUE"])
    return d.set_index(pd.to_datetime(d.TIME_PERIOD)).OBS_VALUE.rename(m)
Y = pd.concat([yc("10Y"), yc("30Y")], axis=1).dropna()
Y.to_csv(os.path.join(H, "ecb_yc_aaa.csv"))
dY = Y.diff().dropna() * 100  # bp
ix = dY.index
per = pd.Series(ix.to_period("M"), index=ix)
pos_from_end = per.groupby(per).cumcount(ascending=False)  # 0 = last trading day
me = pos_from_end <= 2
ev = pd.to_datetime(pd.read_csv(os.path.join(H, "ecb_dates.csv")).date)
d0 = ix.isin(ev); dm1 = pd.Series(d0, index=ix).shift(-1, fill_value=False).values
rows = []
for m in Y.columns:
    for p, a, b in (("2004-14", "2004", "2014"), ("2015-26", "2015", "2026")):
        x = dY[m][a:b]
        for name, mask in (("last3", me), ("ecb_day-1", dm1), ("ecb_day0", d0)):
            mk = pd.Series(mask, index=ix)[a:b]
            e, o = x[mk.values], x[~mk.values]
            t = (e.mean() - o.mean()) / np.sqrt(e.var() / len(e) + o.var() / len(o))
            rows.append(dict(tenor=m, window=name, period=p, n=len(e), mean_bp=round(e.mean(), 2), other_bp=round(o.mean(), 2), t=round(t, 2)))
r = pd.DataFrame(rows)
with open(os.path.join(H, "m3_ecb_yc_monthend.md"), "w") as f:
    f.write("# Euro AAA govt yields: month-end and ECB days (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + r.to_markdown(index=False) + "\n")
print(r.to_string())
