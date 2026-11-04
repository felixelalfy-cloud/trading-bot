import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
d=pd.read_pickle("m5/all5m.pkl"); dd=pd.read_pickle("m5/alld.pkl")
U=[t for t in d.columns.get_level_values(0).unique() if t not in ("QQQ","SPY")]
C=0.05  # % per side
def hm(ts): return ts.strftime("%H:%M")
DEC={"0952":("09:35","09:55"),"1152":("11:35","11:55"),"1452":("14:35","14:55")}  # data bars with start < cutoff (end <= cutoff+... ~15m delay), entry bar start
def sim(bars, side, entry, stop, target):
    """bars after entry (incl. entry bar from its open). returns R, pct"""
    risk=abs(entry-stop)
    for ts,b in bars.iterrows():
        if hm(ts)>="15:35": ex=b.Open; break
        if side>0:
            if b.Low<=stop: ex=stop; break
            if target and b.High>=target: ex=target; break
        else:
            if b.High>=stop: ex=stop; break
            if target and b.Low<=target: ex=target; break
    else: ex=bars.Close.iloc[-1]
    pct=side*(ex/entry-1)*100-2*C
    return pct/ (risk/entry*100), pct
qq=d["QQQ"].dropna(); qq.index=qq.index.tz_convert("America/New_York")
rows=[]
for t in U:
    x=d[t].dropna()
    if x.empty: continue
    x.index=x.index.tz_convert("America/New_York")
    D=dd[t].dropna(); D.index=pd.to_datetime(D.index).date
    days=sorted(set(x.index.date))
    fbv={}  # first-bar volume history
    for day in days:
        g=x[x.index.date==day]
        if len(g)<70: continue
        prev=D[[i<day for i in D.index]]
        if len(prev)<15: continue
        pc=prev.Close.iloc[-1]; atr=(prev.High-prev.Low).iloc[-14:].mean(); op=g.Open.iloc[0]
        gap=(op/pc-1)*100
        hist=[v for k,v in fbv.items() if k<day][-10:]
        rv1=g.Volume.iloc[0]/np.mean(hist) if hist else np.nan
        fbv[day]=g.Volume.iloc[0]
        news= abs(gap)>=3 and (rv1>=2 if rv1==rv1 else True)
        hi20=prev.High.iloc[-20:].max(); lo20=prev.Low.iloc[-20:].min()
        qd=qq[qq.index.date==day]
        for dec,(cut,ent) in DEC.items():
            seen=g[g.index.strftime("%H:%M")<cut]
            # delayed: bars that ended by (decision-15m): start < cut-5m
            seen=seen.iloc[:-1] if len(seen)>1 else seen
            after=g[g.index.strftime("%H:%M")>=ent]
            if after.empty or seen.empty: continue
            last=seen.Close.iloc[-1]; tp=(seen.High+seen.Low+seen.Close)/3; vw=(tp*seen.Volume).sum()/max(seen.Volume.sum(),1)
            hod,lod=seen.High.max(),seen.Low.min(); chg=(last/pc-1)*100
            qseen=qd[qd.index.strftime("%H:%M")<cut]; qchg=(qseen.Close.iloc[-2]/qd.Open.iloc[0]-1)*100 if len(qseen)>1 else 0
            e=after.Open.iloc[0]; R=0.5*atr
            base=dict(t=t,day=day,dec=dec,gap=gap,news=news,rv1=rv1,chg=chg,qchg=qchg)
            def add(name,side,stopd=R,tgtR=2.0):
                st=e-side*stopd; tg=e+side*tgtR*stopd if tgtR else None
                r,p=sim(after,side,e,st,tg); r0,p0=sim(after,side,e,st,None)
                rows.append(dict(base,setup=name,side=side,R=r,pct=p,R_hold=r0,pct_hold=p0,score=abs(gap)*min(rv1 if rv1==rv1 else 1,4)+abs(chg)))
            if dec=="0952":
                if gap>=2 and last>op and last>vw: add("gapgo",1)
                if gap<=-2 and last<op and last<vw: add("gapgo",-1)
                if gap>=2 and last<op and last<vw: add("gapfade",-1)
                if gap<=-2 and last>op and last>vw: add("gapfade",1)   # PLTR/SHOP style reclaim
                if gap>=2 and news and last>vw: add("news_go",1)
                if gap<=-2 and news and last<vw: add("news_go",-1)
            if dec=="1152":
                if chg>=2 and last>vw and last>=hod*0.99: add("mid_trend",1)
                if chg<=-2 and last<vw and last<=lod*1.01: add("mid_trend",-1)
                if chg-qchg>=3 and last>vw: add("rel_strength",1)
                if chg-qchg<=-3 and last<vw: add("rel_strength",-1)
                if last>hi20 : add("break20",1)
                if last<lo20 : add("break20",-1)
            if dec=="1452":
                if chg>=3 and last>=hod*0.99: add("late_trend",1)
                if chg<=-3 and last<=lod*1.01: add("late_trend",-1)
r=pd.DataFrame(rows); r.to_pickle("setups60.pkl"); print(len(r))
