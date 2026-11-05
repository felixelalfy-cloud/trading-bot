import json, numpy as np, pandas as pd, sys
from engine import *
best=json.load(open("best_params.json"))
OCT=[d for d in DAYS if d.month==10]
def run(name,R0,cushion=0.85,dll=10**9,filt=None,days=OCT,params=None):
    p=params or best[name]; out=[]
    for w in range(len(days)-9):
        win=days[w:w+10]; bal=peak=50000; bestd=0; res="FAIL_time"
        for d in win:
            floor=min(peak-2000,50000); dp=0
            s=SIG[name](d,p)
            if s and (filt is None or filt(d)):
                tr=play(d,s); R=min(R0,dll,cushion*(bal-floor)); n=min(50,int(R/(tr["stop_pts"]*PT)))
                if n>=1:
                    pnl=n*tr["pts"]*PT-n*FEE
                    if bal-n*tr["mae"]*PT-n*FEE<=floor: res="FAIL_mll"; break
                    bal+=pnl; dp=pnl
            peak=max(peak,bal); bestd=max(bestd,dp); prof=bal-50000
            if prof>=3000 and bestd<=0.5*prof: res="PASS"; break
        out.append(res)
    return out
for R0,c in [(1000,0.85),(1500,0.85),(2000,0.85),(1500,1.0),(2000,1.0),(3000,1.0)]:
    o=run("VWAPREV",R0,c); print(f"VWAPREV risk ${R0} cushion {c}: pass {o.count('PASS')}/10, MLL fails {o.count('FAIL_mll')}, time fails {o.count('FAIL_time')}")
