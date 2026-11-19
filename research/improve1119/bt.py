import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
d=pd.read_pickle("m5.pkl"); dd=pd.read_pickle("d1.pkl")
U=[t for t in d.columns.get_level_values(0).unique() if t!="QQQ"]
C=0.05
hm=lambda ts: ts.strftime("%H:%M")
DEC={"0952":("09:35","09:55"),"1152":("11:35","11:55"),"1452":("14:35","14:55")}
def sim(bars, side, e, stopd, mode):
    stop=e-side*stopd; best=0.0
    tgt=e+side*(4 if mode=="bot" else 2)*stopd
    for ts,b in bars.iterrows():
        if hm(ts)>="15:35": ex=b.Open; break
        lo,hi=(b.Low,b.High)
        if (side>0 and lo<=stop) or (side<0 and hi>=stop): ex=stop; break
        if (side>0 and hi>=tgt) or (side<0 and lo<=tgt): ex=tgt; break
        if mode=="bot":
            fav=(hi-e) if side>0 else (e-lo); best=max(best,fav/stopd)
            if best>=1: stop=max(stop,e) if side>0 else min(stop,e)
            if best>=1.5:
                trail=e+side*(best-1)*stopd
                stop=max(stop,trail) if side>0 else min(stop,trail)
    else: ex=bars.Close.iloc[-1]
    pct=side*(ex/e-1)*100-2*C
    return pct/(stopd/e*100)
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
        pc=prev.Close.iloc[-1]; atr=(prev.High-prev.Low).iloc[-14:].mean()
        qd=q[q.index.date==day]
        for dec,(cut,ent) in DEC.items():
            seen=g[g.index.strftime("%H:%M")<cut]; seen=seen.iloc[:-1] if len(seen)>1 else seen
            after=g[g.index.strftime("%H:%M")>=ent]
            if after.empty or seen.empty: continue
            last=seen.Close.iloc[-1]
            if last<10: continue
            tp=(seen.High+seen.Low+seen.Close)/3; vw=(tp*seen.Volume).sum()/max(seen.Volume.sum(),1)
            qs=qd[qd.index.strftime("%H:%M")<cut]; qs=qs.iloc[:-1] if len(qs)>1 else qs
            qchg=(qs.Close.iloc[-1]/qd.Open.iloc[0]-1)*100
            qtp=(qs.High+qs.Low+qs.Close)/3; qvw=(qtp*qs.Volume).sum()/max(qs.Volume.sum(),1); qbelow=qs.Close.iloc[-1]<qvw
            chg=(last/pc-1)*100; rs=chg-qchg; e=after.Open.iloc[0]
            for side,name,cond in ((-1,"weak_S",rs<=-3 and last<vw),(1,"strong_L",rs>=3 and last>vw),(-1,"fade_S",rs>=3 and last>vw),(1,"buyweak_L",rs<=-3 and last<vw)):
                if cond:
                    for k in (0.5,1.0):
                        for mode in ("fix2","bot"):
                            rows.append(dict(t=t,day=day,dec=dec,setup=name,k=k,mode=mode,rs=rs,
                                mkt_agree=(qbelow if side<0 else not qbelow), qchg=qchg, chg=chg, ext=abs(last-vw)/atr,
                                R=sim(after,side,e,k*atr,mode)))
r=pd.DataFrame(rows); r.to_pickle("bt.pkl"); print(len(r), r.day.min(), r.day.max())
