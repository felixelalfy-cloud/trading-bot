# 13 Nov 2026 night run: calendar days inside his eval window (opex week, monthly opex Fri, pre-Thanksgiving Wed, Black Friday half day)
import pandas as pd, numpy as np, datetime as dt
b=pd.read_parquet('/home/claude/data/nq5_rth.parquet'); b=b[b.index.strftime('%H:%M')<='15:55']
days={d:g for d,g in b.groupby(b.index.date) if len(g)>=40}
D=sorted(days); rng={d:days[d].high.max()-days[d].low.min() for d in D}
full=[d for d in D if len(days[d])>=70]
fs=set(full); ATR={}
_buf=[]
for d in D:
    ATR[d]=np.mean(_buf[-10:]) if len(_buf)>=10 else np.nan
    if d in fs: _buf.append(rng[d])
def vwap(g):
    tp=(g.high+g.low+g.close)/3; v=g.volume.replace(0,1); return (tp*v).cumsum()/v.cumsum()
def tf(d):  # third friday of d's month
    f=dt.date(d.year,d.month,1); f+=dt.timedelta((4-f.weekday())%7); return f+dt.timedelta(14)
def thanks(y):
    f=dt.date(y,11,1); f+=dt.timedelta((3-f.weekday())%7); return f+dt.timedelta(21)
def tag(d):
    t=tf(d); th=thanks(d.year)
    if d==th-dt.timedelta(1): return 'preThanksWed'
    if d==th+dt.timedelta(1): return 'BlackFri'
    if d==t: return 'opexFri_Q' if d.month in (3,6,9,12) else 'opexFri'
    if 0<(t-d).days<=4: return 'opexWk_Q' if d.month in (3,6,9,12) else 'opexWk'
    return 'normal'
def wk(d):
    t=tf(d); mon=t-dt.timedelta(4)
    if d<mon:
        n=(mon-d).days
        return 'wk-1' if n<=7 else 'wk-2+'
    if d<=t: return 'opexwk'
    return 'wk+1' if (d-t).days<=7 else 'wk+2'
def run(at,th,tR,maxvx,seed=None,stopk=0.25,cost=1.5):
    out=[]; rg=np.random.default_rng(seed) if seed is not None else None
    for k,d in enumerate(D):
        if k<60: continue
        g=days[d]; t=list(g.index.strftime('%H:%M'))
        if at not in t: continue
        i=t.index(at); a=ATR[d]
        o=g.open.iloc[0]; h=g.iloc[:i]; c=h.close.iloc[-1]; v=vwap(h); mv=c/o-1
        side=1 if (mv>=th and c>v.iloc[-1]) else (-1 if (mv<=-th and c<v.iloc[-1]) else 0)
        if not side: continue
        sg=np.sign(h.close.values-v.values); vx=int((np.diff(sg)!=0).sum())
        if vx>maxvx: continue
        if rg is not None: side=int(rg.choice([-1,1]))
        e=g.open.iloc[i]; s=stopk*a; st=e-side*s; tg=e+side*tR*s; ex=None; H=g.high.values; L=g.low.values
        for j in range(i,len(g)):
            if (side>0 and L[j]<=st) or (side<0 and H[j]>=st): ex=st; break
            if (side>0 and H[j]>=tg) or (side<0 and L[j]<=tg): ex=tg; break
        if ex is None: ex=g.close.iloc[-1]
        out.append(dict(d=d,y=d.year,R=(side*(ex-e)-cost)/s,tag=tag(d),wk=wk(d),rngx=rng[d]/a))
    return pd.DataFrame(out)
# day-level range by tag (all days)
R=pd.DataFrame([dict(d=d,tag=tag(d),wk=wk(d),rx=rng[d]/np.mean([rng[q] for q in D[k-10:k]])) for k,d in enumerate(D) if k>=10])
print('days & range vs 10d avg by tag:\n',R.groupby('tag').rx.agg(['size','mean']).round(2).T)
for nm,at,th,tR,mvx in [('TREND-A v3s','10:30',0.004,2,2),('TREND11 v3s','11:00',0.0,3,4)]:
    df=run(at,th,tR,mvx); df.to_pickle(f'/home/claude/work/cal_{nm[:7]}.pkl')
    print('\n==',nm,'all n',len(df),'%.3fR'%df.R.mean())
    g=df.groupby('tag').R.agg(['size','mean','median']).round(3); g['win%']=df.groupby('tag').R.apply(lambda z:round(100*(z>0).mean()))
    g['15-20']=df[df.y<=2020].groupby('tag').R.mean().round(2); g['21-25']=df[df.y>=2021].groupby('tag').R.mean().round(2)
    g['yrs+']=df.groupby(['tag','y']).R.mean().gt(0).groupby('tag').sum().astype(str)+'/'+df.groupby('tag').y.nunique().astype(str)
    print(g.to_string())
    print('  by week vs opex:',df.groupby('wk').R.agg(['size','mean']).round(3).T.to_dict()); print('  wk 15-20:',df[df.y<=2020].groupby('wk').R.mean().round(2).to_dict(),' 21-25:',df[df.y>=2021].groupby('wk').R.mean().round(2).to_dict())
    rnd=pd.concat([run(at,th,tR,mvx,seed=s) for s in (1,)]); print('  coin-flip:',rnd.groupby('tag').R.mean().round(3).to_dict())
