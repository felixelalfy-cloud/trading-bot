"""21 Nov: ORB 30 second chance. After the first ORB trade stops out, take the next 5-min close beyond the OR (either side / opposite only / same only) before 11:30. NQ=F 5m, 60d, 1 tick slip/side, cap 40, 3R."""
import numpy as np, pandas as pd, yfinance as yf, warnings; warnings.filterwarnings("ignore")
NY="America/New_York"; SL=0.25
x=yf.download("NQ=F",period="60d",interval="5m",progress=False,prepost=True); x.columns=[c[0] if isinstance(c,tuple) else c for c in x.columns]
x.index=x.index.tz_convert(NY); rth=x.between_time("09:30","15:55")
BY={d:g for d,g in rth.groupby(rth.index.date) if len(g)>=70}; DAYS=sorted(BY); hm=lambda t:t.strftime("%H:%M")
def trade(aft,k,side,hi,lo,cap=40,tgt=3):
    e=aft.Open.iloc[k+1]+side*SL; st=max(min(abs(e-(lo if side>0 else hi)),cap),10); stop=e-side*st; tg=e+side*tgt*st
    for j in range(k+1,len(aft)):
        ts,c=aft.index[j],aft.iloc[j]
        if hm(ts)>="15:55": return (side*(c.Open-e)-SL)/st,"eod",j
        if (side>0 and c.Low<=stop) or (side<0 and c.High>=stop): return (side*(stop-e)-SL)/st,"stop",j
        if (side>0 and c.High>=tg) or (side<0 and c.Low<=tg): return (side*(tg-e)-SL)/st,"tgt",j
    return (side*(aft.Close.iloc[-1]-e)-SL)/st,"eod",len(aft)-1
def day(d,mode):
    g=BY[d]; orb=g[g.index.strftime("%H:%M")<"10:00"]; hi,lo=orb.High.max(),orb.Low.min(); aft=g[g.index.strftime("%H:%M")>="10:00"]
    out=[]; k=0; first_side=None
    while k<len(aft)-1:
        if hm(aft.index[k])>="11:30": break
        b=aft.iloc[k]; side=1 if b.Close>hi else (-1 if b.Close<lo else 0)
        if side and first_side is not None:
            if mode=="opp" and side==first_side: side=0
            if mode=="same" and side!=first_side: side=0
        if side:
            r,why,j=trade(aft,k,side,hi,lo); out.append(r)
            if first_side is None: first_side=side
            if why!="stop" or mode=="none" or len(out)>=2: break
            k=j+1; continue
        k+=1
    return out
half=DAYS[len(DAYS)//2]
for mode in ["none","any","opp","same"]:
    tot={d:day(d,mode) for d in DAYS}
    s=pd.Series({d:sum(v) for d,v in tot.items()}); n=sum(len(v) for v in tot.values())
    sec=[v[1] for v in tot.values() if len(v)>1]
    a=s[[d<half for d in s.index]].sum(); b=s[[d>=half for d in s.index]].sum()
    print(f"{mode:5s} trades {n:3d} total {s.sum():+6.1f}R  1st half {a:+.1f} 2nd {b:+.1f}  2nd-try n {len(sec)} avg {np.mean(sec) if sec else 0:+.2f}R  worst day {s.min():+.1f}R")
print(len(DAYS),DAYS[0],DAYS[-1])
