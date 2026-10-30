# Rule versions of two Claude-bot alert types, tested on 1-hour bars (~2 years, yfinance).
# R = result in units of risk (stop distance). Costs: 0.05R per trade subtracted.
import yfinance as yf, pandas as pd, numpy as np
T = open("research/earnings_study.py").read().split('"""')[1].split()
T = [t for t in T if t != "SQ"]
raw = yf.download(T, period="729d", interval="60m", progress=False, group_by="ticker", auto_adjust=False)
res = []
def run(b, i, side, stop, typ, hour):
    e = b.Close.iloc[i]; risk = abs(e-stop)
    if risk <= 0 or risk/e > 0.05: return
    tgt = e + side*2*risk; r = None
    for j in range(i+1, len(b)):
        h, l = b.High.iloc[j], b.Low.iloc[j]
        if (side==1 and l<=stop) or (side==-1 and h>=stop): r=-1; break
        if (side==1 and h>=tgt) or (side==-1 and l<=tgt): r=2; break
    if r is None: r = side*(b.Close.iloc[-1]-e)/risk
    res.append(dict(type=typ, hour=hour, side=side, R=r-0.05, day=str(b.index[0].date())))
for t in T:
    try: p = raw[t].dropna()
    except KeyError: continue
    p.index = p.index.tz_convert("America/New_York")
    days = list(p.groupby(p.index.date))
    for k in range(1, len(days)):
        prev_c = days[k-1][1].Close.iloc[-1]; b = days[k][1]
        if len(b) < 6 or b.index[0].hour != 9: continue
        gap = b.Open.iloc[0]/prev_c - 1
        # gap-and-go: gap >3%, first hour closes in gap direction -> enter at 10:30, stop = first-hour extreme
        if gap > 0.03 and b.Close.iloc[0] > b.Open.iloc[0]: run(b, 0, 1, b.Low.iloc[0], "gap-and-go", 10)
        if gap < -0.03 and b.Close.iloc[0] < b.Open.iloc[0]: run(b, 0, -1, b.High.iloc[0], "gap-and-go", 10)
        # hour-momentum (chasing): last hour +/-1.5% and day +/-3% -> enter at that bar's close
        for i in range(1, len(b)-1):
            hr = b.index[i].hour + 1
            last1h = b.Close.iloc[i]/b.Close.iloc[i-1]-1; day = b.Close.iloc[i]/prev_c-1
            if last1h > 0.015 and day > 0.03: run(b, i, 1, b.Low.iloc[i], "hour-momentum", hr); break
            if last1h < -0.015 and day < -0.03: run(b, i, -1, b.High.iloc[i], "hour-momentum", hr); break
df = pd.DataFrame(res)
mid = sorted(df.day)[len(df)//2]; df["half"] = np.where(df.day < mid, "older", "newer"); print("period", df.day.min(), "to", df.day.max())
def show(g, label):
    print(f"{label:34s} n={len(g):4d}  avg {g.R.mean():+.2f}R  win {np.mean(g.R>0)*100:3.0f}%  total {g.R.sum():+.0f}R")
for typ, g in df.groupby("type"):
    print(f"\n## {typ}"); show(g, "all")
    for h, gg in g.groupby("half"): show(gg, f"  {h} half")
    for s, gg in g.groupby("side"): show(gg, "  long" if s==1 else "  short")
    if typ == "hour-momentum":
        for h, gg in g.groupby(pd.cut(g.hour, [10, 12, 13, 14, 16], labels=["entry 11-12","entry 13","entry 14","entry 15-16"])): show(gg, f"  {h}")
