import pandas as pd, numpy as np
x=pd.read_csv("qqq_1h_730.csv",index_col=0); x.index=pd.to_datetime(x.index,utc=True).tz_convert("America/New_York")
x["d"]=x.index.date
rows=[]
for d,g in x.groupby("d"):
    if len(g)<7: continue
    pre=g[g.index.strftime("%H:%M")<"15:30"]; last=g[g.index.strftime("%H:%M")=="15:30"]
    if last.empty or pre.empty: continue
    rows.append(dict(d=d,H=g.High.max(),L=g.Low.min(),C=g.Close.iloc[-1],H5=pre.High.max(),L5=pre.Low.min(),P5=last.Open.iloc[0]))
D=pd.DataFrame(rows).set_index("d")
def run(mode,thr=0.1,cost=0.0002):
    on=False; eq=1.0; px_in=None; n=0; curve=[]
    H,L,C,H5,L5,P5=[D[c].values for c in "H L C H5 L5 P5".split()]
    for i in range(1,len(D)):
        if mode=="close": h,l,p=H[i],L[i],C[i]
        else: h,l,p=H5[i],L5[i],P5[i]
        # mark to market at today's trade price vs yesterday's
        if on: eq*= p/px_prev
        if on and p>H[i-1]: on=False; eq*=1-cost
        elif not on and h>l and (p-l)/(h-l)<thr: on=True; n+=1; eq*=1-cost
        px_prev=p; curve.append(eq)
    c=np.array(curve); dd=(c/np.maximum.accumulate(c)-1).min()
    return eq, n, dd
for m in ["close","15:30"]:
    eq,n,dd=run(m); yrs=len(D)/252
    print(f"{m:6} IBS sleeve: total {(eq-1)*100:+.1f}%  /yr {(eq**(1/yrs)-1)*100:+.1f}%  entries {n}  maxDD {dd*100:.1f}%")
print("days",len(D))
