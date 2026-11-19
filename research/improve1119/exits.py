import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
d=pd.read_pickle("m5.pkl"); dd=pd.read_pickle("d1.pkl")
U=[t for t in d.columns.get_level_values(0).unique() if t!="QQQ"]
C=0.03  # % per side (Alpaca no commission; spread+slippage on liquid stocks)
hm=lambda ts: ts.strftime("%H:%M")
DEC={"0952":("09:35","09:55"),"1152":("11:35","11:55")}
MODES={"fix2":(None,None,2),"fix3":(None,None,3),"bot":(1.0,1.5,4),"be15":(1.5,2.0,4),"tr_only":(None,1.5,4),"hold":(None,None,None)}
def sim(H,L,O,Cl,T,side,e,sd,mode):
    be,trs,tg=MODES[mode]; stop=e-side*sd; best=0.0; tgt=e+side*tg*sd if tg else None
    for i in range(len(H)):
        if T[i]>="15:35": ex=O[i]; break
        if (side>0 and L[i]<=stop) or (side<0 and H[i]>=stop): ex=stop; break
        if tgt is not None and ((side>0 and H[i]>=tgt) or (side<0 and L[i]<=tgt)): ex=tgt; break
        fav=(H[i]-e) if side>0 else (e-L[i]); best=max(best,fav/sd)
        if be is not None and best>=be: stop=max(stop,e) if side>0 else min(stop,e)
        if trs is not None and best>=trs:
            tr=e+side*(best-1)*sd; stop=max(stop,tr) if side>0 else min(stop,tr)
    else: ex=Cl[-1]
    return (side*(ex/e-1)*100-2*C)/(sd/e*100)
q=d["QQQ"].dropna(); q.index=q.index.tz_convert("America/New_York")
rows=[]
for t in U:
    x=d[t].dropna()
    if x.empty: continue
    x.index=x.index.tz_convert("America/New_York")
    D=dd[t].dropna(); D.index=pd.to_datetime(D.index).date
    for day in sorted(set(x.index.date)):
        g=x[x.index.date==day]
        if len(g)<70: continue
        prev=D[[i<day for i in D.index]]
        if len(prev)<15: continue
        pc=prev.Close.iloc[-1]; atr=(prev.High-prev.Low).iloc[-14:].mean(); qd=q[q.index.date==day]
        for dec,(cut,ent) in DEC.items():
            seen=g[g.index.strftime("%H:%M")<cut]; seen=seen.iloc[:-1] if len(seen)>1 else seen
            after=g[g.index.strftime("%H:%M")>=ent]
            if after.empty or seen.empty: continue
            last=seen.Close.iloc[-1]
            if last<10: continue
            tp=(seen.High+seen.Low+seen.Close)/3; vw=(tp*seen.Volume).sum()/max(seen.Volume.sum(),1)
            qs=qd[qd.index.strftime("%H:%M")<cut]; qs=qs.iloc[:-1] if len(qs)>1 else qs
            rs=(last/pc-1)*100-(qs.Close.iloc[-1]/qd.Open.iloc[0]-1)*100
            side=-1 if (rs<=-3 and last<vw) else (1 if (rs>=3 and last>vw) else 0)
            if not side: continue
            e=after.Open.iloc[0]; H,L,O,Cl=after.High.values,after.Low.values,after.Open.values,after.Close.values; T=[hm(z) for z in after.index]
            rec=dict(t=t,day=day,dec=dec,side=side)
            for m in MODES: rec[m]=sim(H,L,O,Cl,T,side,e,0.5*atr,m)
            rows.append(rec)
r=pd.DataFrame(rows); r.to_pickle("exits.pkl")
days=sorted(r.day.unique()); t1,t2=days[len(days)//3],days[2*len(days)//3]
r["third"]=[1 if d<t1 else (2 if d<t2 else 3) for d in r.day]
for nm,s in (("all signals",r),("weak_S (short)",r[r.side<0]),("strong (long)",r[r.side>0])):
    print(nm, "n",len(s))
    for m in MODES: print(f"  {m:8s} avg {s[m].mean():+.3f}  thirds " + " ".join(f"{s[s.third==k][m].mean():+.3f}" for k in (1,2,3)) + f"  win {(s[m]>0).mean()*100:.0f}%")
