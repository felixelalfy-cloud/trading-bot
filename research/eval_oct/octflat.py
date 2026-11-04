import json, numpy as np, pandas as pd
from engine import *
best=json.load(open("best_params.json")); risk=json.load(open("best_risk.json"))
OCT=[d for d in DAYS if d.month==10]; IS=[d for d in DAYS if d.month<10]
rows=[]
for name in best:
    for lab,ds in (("pre-Oct (in-sample)",IS),("October (test)",OCT)):
        R=[]
        for d in ds:
            s=SIG[name](d,best[name])
            if s: tr=play(d,s); R.append((tr["pts"]-FEE/PT)/tr["stop_pts"])
        R=np.array(R); rows.append(dict(playbook=name,period=lab,trades=len(R),avg_R=round(R.mean(),3) if len(R) else 0,win_pct=round((R>0).mean()*100) if len(R) else 0,
              total_R=round(R.sum(),2),usd_at_size=round(R.sum()*risk[name])))
F=pd.DataFrame(rows); F.to_csv("oct_flat.csv",index=False); print(F.to_string(index=False))
