import pandas as pd, numpy as np, os
q=pd.read_csv("qqq_1h_730.csv",index_col=0); q.index=pd.to_datetime(q.index,utc=True).tz_convert("America/New_York")
qo={d:g.Open.iloc[0] for d,g in q.groupby(q.index.date)}; q2={d:g.Close.iloc[1] for d,g in q.groupby(q.index.date) if len(g)>2}
rows=[]; C=0.05
for f in os.listdir("h1"):
    x=pd.read_csv("h1/"+f,index_col=0); x.index=pd.to_datetime(x.index,utc=True).tz_convert("America/New_York")
    dl=x.groupby(x.index.date).agg(H=("High","max"),L=("Low","min"),Cl=("Close","last"))
    atr=(dl.H-dl.L).rolling(14).mean().shift(1); pc=dl.Cl.shift(1)
    for day,g in x.groupby(x.index.date):
        if len(g)<7 or day not in q2 or pd.isna(atr.get(day)): continue
        seen=g.iloc[:2]; last=seen.Close.iloc[-1]; tp=(seen.High+seen.Low+seen.Close)/3; vw=(tp*seen.Volume).sum()/max(seen.Volume.sum(),1)
        rs=(last/pc[day]-1)*100-(q2[day]/qo[day]-1)*100
        if not (rs<=-3 and last<vw): continue
        e=g.Open.iloc[2]; R=0.5*atr[day]; st=e+R; tg=e-2*R; ex=None
        for _,b in g.iloc[2:].iterrows():
            if b.High>=st: ex=st; break
            if b.Low<=tg: ex=tg; break
        if ex is None: ex=g.Close.iloc[-1]
        rows.append(dict(t=f[:-4],day=day,rs=rs,gap=(g.Open.iloc[0]/pc[day]-1)*100,R=((e-ex)/e*100-2*C)/(R/e*100)))
r=pd.DataFrame(rows).sort_values("day"); r["q"]=pd.qcut(range(len(r)),4,labels=["Q1","Q2","Q3","Q4"])
print("2y hourly, short rs<=-3 below VWAP at 11:30:",len(r),"trades | mean %.3fR | t %.2f"%(r.R.mean(),r.R.mean()/r.R.std()*np.sqrt(len(r))))
print(r.groupby("q").R.agg(["count","mean"]).round(3).T)
print("max 1/day:", r.sort_values("rs").groupby("day").head(1).R.agg(["count","mean"]).round(3).to_dict())
print("gap<=-3 subset:", r[r.gap<=-3].R.agg(["count","mean"]).round(3).to_dict(), "| no gap:", r[r.gap.abs()<3].R.agg(["count","mean"]).round(3).to_dict())
import datetime as dt
w=r[r.day>=dt.date(2026,8,11)]
print("SAME hourly method, last 60 days only:",len(w),"trades mean %.3fR"%w.R.mean())
for a,b_ in [("2024-11","2025-05"),("2025-05","2025-11"),("2025-11","2026-05"),("2026-05","2026-08-11")]:
    s=r[(r.day>=pd.Timestamp(a+"-01" if len(a)==7 else a).date())&(r.day<pd.Timestamp(b_+"-01" if len(b_)==7 else b_).date())]
    print(a,"->",b_,len(s),round(s.R.mean(),3))
