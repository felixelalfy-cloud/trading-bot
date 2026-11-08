import pandas as pd, numpy as np
x=pd.read_parquet('/home/claude/data/es/es.parquet')[['open','high','low','close','volume']]
x.index=x.index.tz_convert('America/New_York'); r=x.between_time('09:30','15:59')
b=r.resample('5min',label='left',closed='left').agg({'open':'first','high':'max','low':'min','close':'last','volume':'sum'}).dropna()
b=b[b.index.strftime('%H:%M')<='15:55']
days={d:g for d,g in b.groupby(b.index.date) if len(g)>=70}; D=sorted(days); rng={d:days[d].high.max()-days[d].low.min() for d in D}
def vw(g):
    tp=(g.high+g.low+g.close)/3; v=g.volume.replace(0,1); return (tp*v).cumsum()/v.cumsum()
def run(at,th,tR,stopk=0.25,cost=0.5):
    out=[]
    for k,d in enumerate(D):
        if k<60: continue
        g=days[d]; t=list(g.index.strftime('%H:%M'))
        if at not in t: continue
        i=t.index(at); a=np.mean([rng[p] for p in D[k-10:k]]); o=g.open.iloc[0]; c=g.close.iloc[i-1]; v=vw(g.iloc[:i]).iloc[-1]; mv=c/o-1
        side=1 if (mv>=th and c>v) else (-1 if (mv<=-th and c<v) else 0)
        if not side: continue
        e=g.open.iloc[i]; s=stopk*a; st=e-side*s; tg=e+side*tR*s; ex=None; H=g.high.values; L=g.low.values
        for j in range(i,len(g)):
            if (side>0 and L[j]<=st) or (side<0 and H[j]>=st): ex=st; break
            if (side>0 and H[j]>=tg) or (side<0 and L[j]<=tg): ex=tg; break
        if ex is None: ex=g.close.iloc[-1]
        out.append(dict(d=d,y=d.year,R=(side*(ex-e)-cost)/s))
    return pd.DataFrame(out)
print('ES days',len(D),D[0],D[-1])
for nm,at,th,tR in [('TREND-A','10:30',0.004,2),('TREND-A ES-scaled th0.3%','10:30',0.003,2),('TREND-A 10:00','10:00',0.004,2),('TREND-A 11:00','11:00',0.004,2),('TREND11','11:00',0.0,3)]:
    df=run(at,th,tR); print('%-26s n=%d meanR %.3f'%(nm,len(df),df.R.mean()), df.groupby('y').R.mean().round(2).to_dict())
