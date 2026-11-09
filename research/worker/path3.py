# Path 3: second setup on days WITHOUT a (v3) TREND-A trade. New ingredient: efficiency-ratio filter.
import sys; sys.path.insert(0,'/home/claude/work')
import pandas as pd, numpy as np
from trend import days, D, rng, vwap
A,B,FA,FB=pd.read_pickle('chop.pkl'); Adays=set(A[A.er>=0.36].index)
COST=1.5
def run(at,th,erm,tg,stopk=0.25):
    out=[]
    for k,d in enumerate(D):
        if k<60 or d in Adays: continue
        g=days[d]; t=list(g.index.strftime('%H:%M'))
        if at not in t: continue
        i=t.index(at); h=g.iloc[:i]; atr=np.mean([rng[p] for p in D[k-10:k]]); o=h.open.iloc[0]; c=h.close.values; v=vwap(h).iloc[-1]
        er=abs(c[-1]-o)/max(np.abs(np.diff(np.r_[o,c])).sum(),1e-9); mv=c[-1]/o-1
        s=1 if (mv>=th and c[-1]>v) else (-1 if (mv<=-th and c[-1]<v) else 0)
        if not s or er<erm: continue
        e=g.open.iloc[i]; st=stopk*atr; ex=None; H=g.high.values; L=g.low.values
        for j in range(i,len(g)):
            if (s>0 and L[j]<=e-st) or (s<0 and H[j]>=e+st): ex=e-s*st; break
            if (s>0 and H[j]>=e+tg*st) or (s<0 and L[j]<=e-tg*st): ex=e+s*tg*st; break
        if ex is None: ex=g.close.iloc[-1]
        out.append(dict(d=d,y=d.year,R=(s*(ex-e)-COST)/st))
    return pd.DataFrame(out)
for at in ['11:00','11:30','12:00','12:30']:
    for th in [0.002,0.004]:
        for erm in [0.0,0.3,0.4]:
            for tg in [2,3]:
                df=run(at,th,erm,tg)
                if len(df)<60: continue
                yr=df.groupby('y').R.mean()
                print(f'{at} th{th} er>={erm} {tg}R n{len(df):4d} R {df.R.mean():+.3f} yrs+ {(yr>0).sum()}/{len(yr)} 15-20 {df[df.y<=2020].R.mean():+.3f} 21-25 {df[df.y>2020].R.mean():+.3f}')
