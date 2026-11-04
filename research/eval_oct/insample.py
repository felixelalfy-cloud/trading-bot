import itertools, numpy as np, pandas as pd, json
from engine import *
IS=[d for d in DAYS if d<pd.Timestamp("2026-10-01").date()]
grids={
 "ORB":[dict(or_end=o,cap=c,tgt=t,last="11:30") for o in ("09:45","10:00") for c in (40,60,90) for t in (1.5,2,3)],
 "TREND":[dict(at=a,th=h,stopA=s,tgt=t) for a in ("10:30","11:00") for h in (0.2,0.4) for s in (0.25,0.4) for t in (1.5,2,3)],
 "GAPFADE":[dict(min_gap=m,stopA=s,tgt=t) for m in (0.15,0.3) for s in (0.25,0.4) for t in ("fill",1.5,2)],
 "VWAPREV":[dict(at=a,k=k,stopA=s,tgt=t) for a in ("11:30","13:00") for k in (0.15,0.3) for s in (0.25,0.4) for t in ("vwap",1.5)],
 "LASTHOUR":[dict(at=a,th=h,stopA=s) for a in ("14:30","15:00") for h in (0.3,0.6) for s in (0.2,0.35)],
}
best={}
for name,G in grids.items():
    res=[]
    for p in G:
        R=[]
        for d in IS:
            try: s=SIG[name](d,p)
            except Exception: s=None
            if s: tr=play(d,s); R.append((tr["pts"]-FEE/PT)/tr["stop_pts"])
        if len(R)>=8: res.append((np.mean(R),len(R),p))
    res.sort(key=lambda x:-x[0]); m,n,p=res[0]
    best[name]=p; print(f"{name:9} best in-sample {m:+.2f}R n={n}  params {p}   | median of grid {np.median([r[0] for r in res]):+.2f}R")
json.dump(best,open("best_params.json","w"),indent=1,default=str)
