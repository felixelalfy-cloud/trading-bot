import json, numpy as np, pandas as pd
from engine import *
rows=[]
for d in DAYS:
    g=BY[d]; atr=prior_atr(d)
    if atr is None: continue
    pre=g[g.index.strftime("%H:%M")<"11:30"]; aft=g[g.index.strftime("%H:%M")>="11:30"]
    last=pre.Close.iloc[-1]; vw=vwap(pre).iloc[-1]; dev=(last-vw)/atr
    if abs(dev)<0.15: continue
    mr=(pre.High.max()-pre.Low.min())/atr
    e=aft.Open.iloc[0]; st=0.25*atr
    for mode,side in (("revert",-np.sign(dev)),("follow",np.sign(dev))):
        tr=play(d,(aft.index[0],int(side),e,st,1.5*st if mode=="revert" else 3*st))
        rows.append(dict(day=d,per="Oct-Nov" if d.month>=10 else "Aug-Sep",mode=mode,mr=mr,R=(tr["pts"]-FEE/PT)/st))
X=pd.DataFrame(rows); X["morning"]=pd.cut(X.mr,[0,0.55,0.75,9],labels=["quiet <0.55","mid","busy >0.75"])
print(X.pivot_table(index=["morning","mode"],columns="per",values="R",aggfunc=["mean","count"]).round(2))
# adaptive rule decided a priori: quiet -> revert, busy -> follow, mid -> skip
A=X[((X.morning=="quiet <0.55")&(X["mode"]=="revert"))|((X.morning=="busy >0.75")&(X["mode"]=="follow"))]
print("\nADAPTIVE (quiet->revert, busy->follow):"); print(A.groupby("per").R.agg(["count","mean"]).round(2))
