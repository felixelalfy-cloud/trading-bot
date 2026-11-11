# 11 Nov 2026: does "trade WITH the opening gap" hold on ES (2020-11..2024-07, independent market)?
import pandas as pd, numpy as np
x=pd.read_parquet('/home/claude/data/es/es.parquet')[['instrument_id','open','high','low','close','volume']]
x.index=x.index.tz_convert('America/New_York')
cl_all=x.between_time('15:59','15:59')  # last RTH minute close
r=x.between_time('09:30','15:59')
b=r.resample('5min',label='left',closed='left').agg({'instrument_id':'last','open':'first','high':'max','low':'min','close':'last','volume':'sum'}).dropna()
b=b[b.index.strftime('%H:%M')<='15:55']
days={d:g for d,g in b.groupby(b.index.date) if len(g)>=70}; D=sorted(days); rng={d:days[d].high.max()-days[d].low.min() for d in D}
def vw(g):
    tp=(g.high+g.low+g.close)/3; v=g.volume.replace(0,1); return (tp*v).cumsum()/v.cumsum()
def run(at,th,tR,maxvx,stopk=0.25,cost=0.5):
    out=[]
    for k,d in enumerate(D):
        if k<60: continue
        g=days[d]; p=days[D[k-1]]
        if g.instrument_id.iloc[0]!=p.instrument_id.iloc[-1]: continue   # skip roll days (gap meaningless)
        t=list(g.index.strftime('%H:%M'))
        if at not in t: continue
        i=t.index(at); a=np.mean([rng[q] for q in D[k-10:k]]); o=g.open.iloc[0]; h=g.iloc[:i]; c=h.close.iloc[-1]; v=vw(h)
        mv=c/o-1; vv=v.iloc[-1]
        side=1 if (mv>=th and c>vv) else (-1 if (mv<=-th and c<vv) else 0)
        if not side: continue
        sg=np.sign(h.close.values-v.values); vx=int((np.diff(sg)!=0).sum())
        if vx>maxvx: continue
        gap=o/p.close.iloc[-1]-1
        e=g.open.iloc[i]; s=stopk*a; st=e-side*s; tg=e+side*tR*s; ex=None; H=g.high.values; L=g.low.values
        for j in range(i,len(g)):
            if (side>0 and L[j]<=st) or (side<0 and H[j]>=st): ex=st; break
            if (side>0 and H[j]>=tg) or (side<0 and L[j]<=tg): ex=tg; break
        if ex is None: ex=g.close.iloc[-1]
        out.append(dict(d=d,y=d.year,R=(side*(ex-e)-cost)/s,gs=gap*side))
    return pd.DataFrame(out)
print('ES days',len(D),D[0],D[-1])
for nm,at,th,tR,mvx in [('TREND-A th.3','10:30',0.003,2,2),('TREND-A th.4','10:30',0.004,2,2),('TREND11','11:00',0.0,3,4)]:
    df=run(at,th,tR,mvx)
    for gth in (0.002,0.003):   # ES gaps are smaller than NQ: try 0.2% too
        gb=pd.cut(df.gs,[-1,-gth,gth,1],labels=['against','flat','with'])
        t=df.groupby(gb,observed=True).R.agg(['size','mean']).round(3)
        print(nm,'gap th',gth,t.to_dict()); print('   by year with:',df[gb=='with'].groupby('y').R.mean().round(2).to_dict(),' flat:',df[gb=='flat'].groupby('y').R.mean().round(2).to_dict())
