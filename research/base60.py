import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
exec(open("setups60.py").read().split("qq=d[")[0])   # reuse loaders + sim
qq=d["QQQ"].dropna(); qq.index=qq.index.tz_convert("America/New_York")
rows=[]
for t in U:
    x=d[t].dropna()
    if x.empty: continue
    x.index=x.index.tz_convert("America/New_York"); D=dd[t].dropna(); D.index=pd.to_datetime(D.index).date
    for day in sorted(set(x.index.date)):
        g=x[x.index.date==day]
        if len(g)<70: continue
        prev=D[[i<day for i in D.index]]
        if len(prev)<15: continue
        pc=prev.Close.iloc[-1]; atr=(prev.High-prev.Low).iloc[-14:].mean()
        seen=g[g.index.strftime("%H:%M")<"11:35"].iloc[:-1]; after=g[g.index.strftime("%H:%M")>="11:55"]
        last=seen.Close.iloc[-1]; tp=(seen.High+seen.Low+seen.Close)/3; vw=(tp*seen.Volume).sum()/seen.Volume.sum()
        qd=qq[qq.index.date==day]; qs=qd[qd.index.strftime("%H:%M")<"11:35"]; qchg=(qs.Close.iloc[-2]/qd.Open.iloc[0]-1)*100
        chg=(last/pc-1)*100; e=after.Open.iloc[0]; R=0.5*atr
        for side in (1,-1):
            r,p=sim(after,side,e,e-side*R,e+side*2*R)
            rows.append(dict(t=t,day=day,side=side,rs=chg-qchg,vw=last>vw,R=r,qday=(qd.Close.iloc[-1]/qd.Open.iloc[0]-1)*100))
b=pd.DataFrame(rows); b.to_pickle("base60.pkl")
days=sorted(b.day.unique()); mid=days[len(days)//2]
def show(lab,x):
    t=x.R.mean()/x.R.std()*np.sqrt(len(x)); h1=x[x.day<mid].R.mean(); h2=x[x.day>=mid].R.mean()
    print(f"{lab:48} n={len(x):5} {x.R.mean():+.3f}R t {t:+.2f} | halves {h1:+.2f} {h2:+.2f}")
show("BASELINE short every stock 11:55",b[b.side==-1]); show("BASELINE long every stock 11:55",b[b.side==1])
for th in (2,3,4):
    show(f"short weak  rs<=-{th}, below VWAP",b[(b.side==-1)&(b.rs<=-th)&(~b.vw)])
    show(f"short STRONG rs>=+{th} (fade leaders)",b[(b.side==-1)&(b.rs>=th)])
    show(f"short STRONG rs>=+{th}, above VWAP",b[(b.side==-1)&(b.rs>=th)&(b.vw)])
# top-1 per day selection: most extreme
for lab,cond,key,asc in [("TOP1/day: short weakest (rs) below VWAP",(b.side==-1)&(~b.vw),"rs",True),
                         ("TOP1/day: short strongest (rs)",(b.side==-1),"rs",False)]:
    s=b[cond].sort_values(key,ascending=asc).groupby("day").head(1); show(lab,s)
    s3=b[cond].sort_values(key,ascending=asc).groupby("day").head(3); show(lab.replace("TOP1","TOP3"),s3)
print("QQQ open->close avg over period: %.3f%%"%b.groupby("day").qday.first().mean())
