"""19 Nov 2026: does a filter improve the ORB 30 rule Felix trades? NQ=F 5-min, last 60 days. R per trade incl. 1 tick slip/side."""
import numpy as np, pandas as pd, yfinance as yf, warnings; warnings.filterwarnings("ignore")
NY="America/New_York"; SL=0.25
x=yf.download("NQ=F",period="60d",interval="5m",progress=False,prepost=True); x.columns=[c[0] if isinstance(c,tuple) else c for c in x.columns]
x.index=x.index.tz_convert(NY); rth=x.between_time("09:30","15:55")
BY={d:g for d,g in rth.groupby(rth.index.date) if len(g)>=70}; DAYS=sorted(BY); hm=lambda t:t.strftime("%H:%M")
def run(d, cap=40, tgt=3, last="11:30", f_vwap=False, f_prev=False, f_gap=None, or_end="10:00"):
    g=BY[d]; i=DAYS.index(d)
    orb=g[g.index.strftime("%H:%M")<or_end]; hi,lo=orb.High.max(),orb.Low.min(); aft=g[g.index.strftime("%H:%M")>=or_end]
    prev=BY[DAYS[i-1]] if i>0 else None
    for k in range(len(aft)-1):
        if hm(aft.index[k])>=last: return None
        b=aft.iloc[k]; side=1 if b.Close>hi else (-1 if b.Close<lo else 0)
        if not side: continue
        seen=g[g.index<=aft.index[k]]; tp=(seen.High+seen.Low+seen.Close)/3; v=seen.Volume.replace(0,1); vw=(tp*v).sum()/v.sum()
        if f_vwap and ((side>0 and b.Close<vw) or (side<0 and b.Close>vw)): return None
        if f_prev and prev is not None and np.sign(prev.Close.iloc[-1]-prev.Open.iloc[0])!=side: return None
        if f_gap is not None and prev is not None:
            gap=(g.Open.iloc[0]/prev.Close.iloc[-1]-1)*100
            if f_gap=="with" and np.sign(gap)!=side: return None
            if f_gap=="against" and np.sign(gap)==side: return None
        e=aft.Open.iloc[k+1]+side*SL; st=max(min(abs(e-(lo if side>0 else hi)),cap),10)
        stop=e-side*st; tg=e+side*tgt*st
        for ts,c in aft.iloc[k+1:].iterrows():
            if hm(ts)>="15:55": ex=c.Open; break
            if (side>0 and c.Low<=stop) or (side<0 and c.High>=stop): ex=stop; break
            if (side>0 and c.High>=tg) or (side<0 and c.Low<=tg): ex=tg; break
        else: ex=aft.Close.iloc[-1]
        return (side*(ex-e)-SL)/st
    return None
V={"baseline (your rule)":{}, "+VWAP agrees":dict(f_vwap=True), "+prev day same dir":dict(f_prev=True), "+gap same dir":dict(f_gap="with"),
   "+gap opposite":dict(f_gap="against"), "target 2R":dict(tgt=2), "target 4R":dict(tgt=4), "cap 30":dict(cap=30), "cap 60":dict(cap=60),
   "last entry 12:30":dict(last="12:30"), "OR 15 min":dict(or_end="09:45"), "OR 60 min":dict(or_end="10:30", last="12:30")}
half=DAYS[len(DAYS)//2]
print("days",len(DAYS),DAYS[0],"->",DAYS[-1],"split",half)
for nm,kw in V.items():
    res=[(d,run(d,**kw)) for d in DAYS[1:]]; r=pd.Series({d:v for d,v in res if v is not None})
    a=r[[d<half for d in r.index]]; b=r[[d>=half for d in r.index]]
    print(f"{nm:22s} trades {len(r):3d}  avg {r.mean():+.2f}R  total {r.sum():+6.1f}R  win {(r>0).mean()*100:3.0f}%  1st half {a.mean():+.2f}({len(a)})  2nd half {b.mean():+.2f}({len(b)})")
