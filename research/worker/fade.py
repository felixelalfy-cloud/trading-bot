# On low-efficiency (choppy) mornings, does fading back toward VWAP work instead of trend-following?
import sys; sys.path.insert(0,'/home/claude/work')
import pandas as pd, numpy as np
from trend import days, D, rng, vwap
COST=1.5
def run(at,ermax,dmin,tgt,stopk=0.25):
    out=[]
    for k,d in enumerate(D):
        if k<60: continue
        g=days[d]; t=list(g.index.strftime('%H:%M'))
        if at not in t: continue
        i=t.index(at); h=g.iloc[:i]; atr=np.mean([rng[p] for p in D[k-10:k]])
        v=vwap(h).iloc[-1]; c=h.close.values; o=h.open.iloc[0]
        er=abs(c[-1]-o)/max(np.abs(np.diff(np.r_[o,c])).sum(),1e-9)
        dv=(c[-1]-v)/atr
        if er>ermax or abs(dv)<dmin: continue
        side=-int(np.sign(dv)); e=g.open.iloc[i]; s=stopk*atr; st=e-side*s
        tg=v if tgt=='vwap' else e+side*tgt*s; ex=None
        H=g.high.values; L=g.low.values
        for j in range(i,len(g)):
            if (side>0 and L[j]<=st) or (side<0 and H[j]>=st): ex=st; break
            if (side>0 and H[j]>=tg) or (side<0 and L[j]<=tg): ex=tg; break
        if ex is None: ex=g.close.iloc[-1]
        out.append(dict(d=d,y=d.year,R=(side*(ex-e)-COST)/s))
    return pd.DataFrame(out)
for at in ['10:30','11:00','11:30']:
    for ermax in [0.15,0.25]:
        for dmin in [0.1,0.2]:
            for tgt in ['vwap',1,2]:
                df=run(at,ermax,dmin,tgt)
                if len(df)<50: continue
                yr=df.groupby('y').R.mean()
                print(at,ermax,dmin,tgt,'n',len(df),'R %+.3f'%df.R.mean(),'yrs+ %d/%d'%((yr>0).sum(),len(yr)),'15-20 %+.3f 21-25 %+.3f'%(df[df.y<=2020].R.mean(),df[df.y>2020].R.mean()))
