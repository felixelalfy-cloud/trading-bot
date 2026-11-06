"""TREND11 approx on NQ 1h (2y): CPI/PPI days vs other days. Approximation: open=9:00 bar open, VWAP from 9:00, stop/target hit same bar -> stop."""
import pandas as pd, numpy as np, datetime as dt
x=pd.read_csv("nq_1h.csv",index_col=0); x.index=pd.to_datetime(x.index,utc=True).tz_convert("America/New_York")
r=x.between_time("09:00","15:00"); days={d:g for d,g in r.groupby(r.index.date) if len(g)>=7}; D=sorted(days)
rng={d:g.High.max()-g.Low.min() for d,g in days.items()}
CPI="2024-06-12 2024-07-11 2024-08-14 2024-09-11 2024-10-10 2024-11-13 2024-12-11 2025-01-15 2025-02-12 2025-03-12 2025-04-10 2025-05-13 2025-06-11 2025-07-15 2025-08-12 2025-09-11 2025-10-24 2025-12-18".split()
PPI="2024-06-13 2024-07-12 2024-08-13 2024-09-12 2024-10-11 2024-11-14 2024-12-12 2025-01-14 2025-02-13 2025-03-13 2025-04-11 2025-05-15 2025-06-12 2025-07-16 2025-08-14 2025-09-10".split()
FOMC="2024-06-12 2024-07-31 2024-09-18 2024-11-07 2024-12-18 2025-01-29 2025-03-19 2025-05-07 2025-06-18 2025-07-30 2025-09-17 2025-10-29 2025-12-10".split()
tag={**{d:"PPI" for d in PPI},**{d:"CPI" for d in CPI},**{d:"FOMC" for d in FOMC}}
rows=[]
for k,d in enumerate(D):
    if k<11: continue
    g=days[d]; h=g.index.hour
    if 11 not in h or 10 not in h: continue
    o=g.Open.iloc[0]; pre=g[h<11]; tp=(pre.High+pre.Low+pre.Close)/3; v=(tp*pre.Volume).sum()/max(pre.Volume.sum(),1); c=pre.Close.iloc[-1]
    side=1 if (c>o and c>v) else (-1 if (c<o and c<v) else 0)
    if not side: continue
    atr=np.mean([rng[p] for p in D[k-10:k]]); st=0.25*atr; e=g[h==11].Open.iloc[0]; ex=None
    for _,b in g[h>=11].iterrows():
        if (side>0 and b.Low<=e-st) or (side<0 and b.High>=e+st): ex=e-side*st; break
        if (side>0 and b.High>=e+3*st) or (side<0 and b.Low<=e-3*st): ex=e+side*3*st; break
    if ex is None: ex=g.Close.iloc[-1]
    rows.append(dict(d=d,kind=tag.get(str(d),"other"),R=side*(ex-e)/st-2.4/(2*st)))
A=pd.DataFrame(rows); print(len(A),"trades, mean %.2fR"%A.R.mean()); print(A.groupby("kind").R.agg(["count","mean","std"]).round(2))
