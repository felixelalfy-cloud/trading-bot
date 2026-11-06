"""Plan (ORB30+TREND11, Top One 50K) on NQ 5m (yfinance 60d). Tests filters that could change the plan.
Same signal code as tools/plan_forward.py. Costs $2.40/MNQ round trip."""
import numpy as np, pandas as pd, datetime as dt, sys
PT,COST,MAXC,START,TARGET,DD,LOCK,RISK,BUF,W=2.0,2.4,30,50000,3000,2000,50100,750,150,10
x=pd.read_csv("nq_5m.csv",index_col=0); x.index=pd.to_datetime(x.index,utc=True).tz_convert("America/New_York")
r=x.between_time("09:30","15:55"); days={d:g for d,g in r.groupby(r.index.date) if len(g)>=70}; D=sorted(days)
rng={d:g.High.max()-g.Low.min() for d,g in days.items()}
cl={d:g.Close.iloc[-1] for d,g in days.items()}
def vwap(g):
    tp=(g.High+g.Low+g.Close)/3; v=g.Volume.replace(0,np.nan).fillna(1); return (tp*v).cumsum()/v.cumsum()
def run(g,i,side,stop,tgt,cut=None):
    worst=g.Open.iloc[i]
    for j in range(i,len(g)):
        b=g.iloc[j]
        if cut and g.index[j].strftime("%H:%M")>=cut: return b.Open,worst,g.index[j]
        if (side>0 and b.Low<=stop) or (side<0 and b.High>=stop):
            f=(min(stop,b.Open) if side>0 else max(stop,b.Open)) if j>i else stop; return f,f,g.index[j]
        worst=min(worst,b.Low) if side>0 else max(worst,b.High)
        if (side>0 and b.High>=tgt) or (side<0 and b.Low<=tgt): return tgt,worst,g.index[j]
    return g.Close.iloc[-1],worst,g.index[-1]
def signals(d):
    g=days[d]; k=D.index(d); atr=np.mean([rng[p] for p in D[max(0,k-10):k]]) if k else rng[d]; out=[]
    t=[ts.strftime("%H:%M") for ts in g.index]
    hi,lo=g.High.iloc[:6].max(),g.Low.iloc[:6].min(); mid=(hi+lo)/2
    for i in range(6,t.index("12:00")):
        c=g.Close.iloc[i]
        if c>hi or c<lo:
            side=1 if c>hi else -1; e=g.Open.iloc[i+1]
            if abs(e-mid)>=5:
                ex,w,te=run(g,i+1,side,mid,e+side*2*abs(e-mid))
                out.append(dict(d=d,t=t[i+1],te=te.strftime("%H:%M"),setup="ORB30",side=side,entry=e,stop=mid,exit=ex,worst=w,orr=(hi-lo)/atr,atr=atr))
            break
    i=t.index("11:00"); c=g.Close.iloc[i-1]; v=vwap(g).iloc[i-1]; o=g.Open.iloc[0]
    side=1 if (c>o and c>v) else (-1 if (c<o and c<v) else 0)
    if side:
        e=g.Open.iloc[i]; st=0.25*atr; ex,w,te=run(g,i,side,e-side*st,e+side*3*st)
        out.append(dict(d=d,t="11:00",te=te.strftime("%H:%M"),setup="TREND11",side=side,entry=e,stop=e-side*st,exit=ex,worst=w,orr=(hi-lo)/atr,atr=atr))
    return out
SIG={d:signals(d) for d in D[1:]}
def R(s): return s["side"]*(s["exit"]-s["entry"])/abs(s["entry"]-s["stop"])
def er(d,n=5):  # efficiency of prior n days: |net move| / sum of daily ranges
    k=D.index(d)
    if k<n+1: return np.nan
    return abs(cl[D[k-1]]-cl[D[k-1-n]])/sum(rng[p] for p in D[k-n:k])
def evals(keep):
    res=[]
    for s0 in range(1,len(D)):
        bal=hic=START; floor=START-DD; out=None; dd=D[s0:s0+W]
        for d in dd:
            losses=0
            for s in sorted(SIG[d],key=lambda z:z["t"]):
                if losses or not keep(s): continue
                per=abs(s["entry"]-s["stop"])*PT+COST
                c=min(int(RISK//per),int((bal-floor-BUF)//per),MAXC)
                if c<1: continue
                if bal-abs(s["entry"]-s["worst"])*PT*c<=floor: out="BREACH"; break
                p=s["side"]*(s["exit"]-s["entry"])*PT*c-COST*c; bal+=p; losses+=p<0
                if bal-START>=TARGET: out="PASS"; break
            if out: break
            hic=max(hic,bal); floor=max(floor,min(hic-DD,LOCK))
        if out is None: out="TIMEOUT" if len(dd)==W else "open"
        res.append(out)
    f=[o for o in res if o!="open"]
    return f"{sum(o=='PASS' for o in f)}/{len(f)} pass, {sum(o=='BREACH' for o in f)} breach"
A=pd.DataFrame([dict(s,R=R(s),er=er(s["d"])) for d in SIG for s in SIG[d]])
print("days",len(D),D[0],D[-1])
for su,g in A.groupby("setup"): print(su,len(g),"trades mean %.2fR win %.0f%%"%(g.R.mean(),100*(g.R>0).mean()))
print("BASE:",evals(lambda s:True))
o=A[A.setup=="ORB30"]
print("\nORB30 by opening range / 10d avg range (quartiles):"); print(o.groupby(pd.qcut(o.orr,4)).R.agg(["count","mean"]).round(2))
for k in [0.3,0.35,0.4,0.5]:
    print(f"skip ORB if range>{k}x avg:",evals(lambda s,k=k: not(s["setup"]=="ORB30" and s["orr"]>k)), "| skip ORB if range<0.15:",evals(lambda s,k=k: not(s["setup"]=="ORB30" and (s["orr"]>k or s["orr"]<0.15))))
print("\nBy prior-5-day efficiency (trend-week) tercile:"); A["ert"]=pd.qcut(A.er,3,labels=["chop","mid","trend"])
print(A.groupby(["setup","ert"]).R.agg(["count","mean"]).round(2))
med=A.er.median()
for q in [0.2,0.3,0.4]:
    print(f"trade only if 5d efficiency>{q}:",evals(lambda s,q=q: not(er(s['d'])<=q)))
print("\nTREND11 only:",evals(lambda s:s["setup"]=="TREND11"),"| ORB30 only:",evals(lambda s:s["setup"]=="ORB30"))
print("ORB only if range>=0.45x (rest TREND):",evals(lambda s: s["setup"]=="TREND11" or s["orr"]>=0.45))
# first half vs second half of sample (stability)
h=D[len(D)//2]
for su in ["ORB30","TREND11"]:
    g=A[A.setup==su]; print(su,"1st half %.2fR (n%d) 2nd half %.2fR (n%d)"%(g[g.d<h].R.mean(),(g.d<h).sum(),g[g.d>=h].R.mean(),(g.d>=h).sum()))
print(A.tail(12)[["d","setup","side","R","orr"]].round(2).to_string())
