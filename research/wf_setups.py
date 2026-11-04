import pandas as pd, numpy as np, os
q=pd.read_csv("qqq_1h_730.csv",index_col=0); q.index=pd.to_datetime(q.index,utc=True).tz_convert("America/New_York")
Q={d:g for d,g in q.groupby(q.index.date)}
C=0.05; rows=[]
def run(g,k,side,R):
    e=g.Open.iloc[k]; st=e-side*R; tg=e+side*2*R; ex=None
    for _,b in g.iloc[k:].iterrows():
        if (side>0 and b.Low<=st) or (side<0 and b.High>=st): ex=st; break
        if (side>0 and b.High>=tg) or (side<0 and b.Low<=tg): ex=tg; break
    if ex is None: ex=g.Close.iloc[-1]
    return (side*(ex/e-1)*100-2*C)/(R/e*100)
for f in os.listdir("h1"):
    x=pd.read_csv("h1/"+f,index_col=0); x.index=pd.to_datetime(x.index,utc=True).tz_convert("America/New_York")
    dl=x.groupby(x.index.date).agg(H=("High","max"),L=("Low","min"),Cl=("Close","last"))
    atr=(dl.H-dl.L).rolling(14).mean().shift(1); pc=dl.Cl.shift(1)
    for day,g in x.groupby(x.index.date):
        if len(g)<7 or day not in Q or pd.isna(atr.get(day)) or len(Q[day])<7: continue
        qd=Q[day]; R=0.5*atr[day]; p=pc[day]; gap=(g.Open.iloc[0]/p-1)*100
        def st8(k):  # state after k seen bars
            s=g.iloc[:k]; last=s.Close.iloc[-1]; tp=(s.High+s.Low+s.Close)/3; vw=(tp*s.Volume).sum()/max(s.Volume.sum(),1)
            rs=(last/p-1)*100-(qd.Close.iloc[k-1]/qd.Open.iloc[0]-1)*100
            return last,vw,rs,(last/p-1)*100,s.High.max(),s.Low.min()
        def add(name,side,k,score): rows.append(dict(t=f[:-4],day=day,setup=name,R=run(g,k,side,R),score=score))
        last,vw,rs,chg,hod,lod=st8(1)   # 10:30 decision
        if gap>=2 and last>g.Open.iloc[0]: add("gapgo_L",1,1,gap)
        if gap<=-2 and last<g.Open.iloc[0]: add("gapgo_S",-1,1,-gap)
        if gap>=2 and last<g.Open.iloc[0]: add("gapfade_S",-1,1,gap)
        if gap<=-2 and last>g.Open.iloc[0]: add("gapfade_L",1,1,-gap)
        last,vw,rs,chg,hod,lod=st8(2)   # 11:30 decision
        if rs<=-3 and last<vw: add("weak_S",-1,2,-rs); add("weak_L(revert)",1,2,-rs)
        if rs>=3 and last>vw: add("strong_L",1,2,rs); add("strong_S(fade)",-1,2,rs)
        last,vw,rs,chg,hod,lod=st8(5)   # 14:30 decision
        if chg>=3 and last>=hod*0.99: add("late_L",1,5,chg); add("late_fade_S",-1,5,chg)
        if chg<=-3 and last<=lod*1.01: add("late_S",-1,5,-chg); add("late_fade_L",1,5,-chg)
r=pd.DataFrame(rows); r.to_pickle("wf_rows.pkl")
print(r.groupby("setup").R.agg(["count","mean"]).round(3).sort_values("mean"))
