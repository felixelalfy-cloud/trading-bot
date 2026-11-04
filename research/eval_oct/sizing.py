import json, numpy as np, pandas as pd
from engine import *
best=json.load(open("best_params.json")); IS=[d for d in DAYS if d<pd.Timestamp("2026-10-01").date()]
rng=np.random.default_rng(7); out={}
def evalsim(daily, start=50000, tgt=3000, mll=2000):
    bal=start; peak=start; best_day=0
    for i,x in enumerate(daily):
        floor=min(peak-mll, start)  # trails EOD, stops at start balance
        bal+=x
        if bal<=floor: return "fail_mll",i+1
        peak=max(peak,bal); best_day=max(best_day,x)
        prof=bal-start
        if prof>=tgt and best_day<=0.5*prof: return "pass",i+1
    return "fail_time",len(daily)
for name,p in best.items():
    days_R=[]
    for d in IS:
        s=SIG[name](d,p); 
        if s: tr=play(d,s); days_R.append((tr["pts"]*PT, tr["stop_pts"]))
        else: days_R.append((0.0,None))
    res=[]
    for R in (250,400,500,650,800,1000):
        # convert each day's points to $ at size n = floor(R/(stop*2))
        dl=[]
        for pts,st in days_R:
            if st is None: dl.append(0.0); continue
            n=max(1,min(50,int(R/(st*PT)))); dl.append(n*pts-n*FEE)
        dl=np.array(dl); c={"pass":0,"fail_mll":0,"fail_time":0}
        for _ in range(4000):
            r,_=evalsim(rng.choice(dl,10)); c[r]+=1
        res.append((c["pass"]/40,R,c))
    res.sort(key=lambda x:-x[0]); out[name]=res[0][1]
    print(f"{name:9}", "  ".join(f"${R}:{c['pass']/40:.0f}%" for _,R,c in sorted(res,key=lambda x:x[1])), "-> pick $",res[0][1])
json.dump(out,open("best_risk.json","w"))
