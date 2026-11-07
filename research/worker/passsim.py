import pandas as pd, numpy as np, sys, pickle
sys.path.insert(0,'/home/claude/work'); from trend import run, D
def trades(seed=None):
    a=run(at='10:30',th=0.004,stopk=0.25,tgtR=2,seed=seed); b=run(at='11:00',th=0.0,stopk=0.25,tgtR=3,seed=None if seed is None else seed+1000)
    a['k']=0; b['k']=1; t=pd.concat([a,b]); return {d:g.sort_values('k').R.tolist() for d,g in t.groupby('d')}, a.set_index('d').vr.to_dict()|b.set_index('d').vr.to_dict()
def sim(T, starts, risk=750, only_first=False):
    res=[]
    for s in starts:
        k=D.index(s); bal,hic,floor=50000,50000,48000; out='TIMEOUT'
        for d in D[k:k+10]:
            for R in T.get(d,[])[: (1 if only_first else 2)]:
                r=min(risk, bal-floor-150)
                if r<50: break
                bal+=R*r
                if R<0: break
            if bal<=floor: out='BREACH'; break
            if bal-50000>=3000: out='PASS'; break
            hic=max(hic,bal); floor=max(floor,min(hic-2000,50100))
        res.append(out)
    return pd.Series(res).value_counts(normalize=True).round(3).to_dict()
T,vr=trades()
# vr for every day (from any trade day) -> recompute for all days
import trend
rng=trend.rng; Ds=D
vrall={d:np.mean([rng[p] for p in Ds[k-10:k]])/np.mean([rng[p] for p in Ds[k-60:k]]) for k,d in enumerate(Ds) if k>=60}
starts_all=[d for d in Ds[60:-10]]
hi=[d for d in starts_all if vrall[d]>=1.5]; mid=[d for d in starts_all if 1.3<=vrall[d]<1.5]; lo=[d for d in starts_all if vrall[d]<1.3]
print('starts all/lo/mid/hi',len(starts_all),len(lo),len(mid),len(hi))
for nm,st in []:
    print(nm,'v2',sim(T,st),' v2 risk500',sim(T,st,500))
R=[trades(seed=s)[0] for s in range(6)]
for nm,st in [('all',starts_all),('vr>=1.5',hi)]:
    ps=[sim(Ti,st).get('PASS',0) for Ti in R]; print(nm,'RANDOM sides pass mean %.3f'%np.mean(ps))
pickle.dump((T,vrall),open('/home/claude/work/T.pkl','wb'))
