import pandas as pd, numpy as np, sys
sys.path.insert(0,'/home/claude/work'); import trend
from trend import D, days, rng, vwap
COST=1.5
def run(at,th,stopk,tgtR,mode='rule',seed=0,only=None):
    out=[]; rg=np.random.default_rng(seed)
    for k,d in enumerate(D):
        if k<60: continue
        if only is not None and d not in only: continue
        g=days[d]; t=list(g.index.strftime('%H:%M'))
        if at not in t: continue
        i=t.index(at); atr=np.mean([rng[p] for p in D[k-10:k]])
        o=g.open.iloc[0]; c=g.close.iloc[i-1]; v=vwap(g.iloc[:i]).iloc[-1]; mv=c/o-1
        side=1 if (mv>=th and c>v) else (-1 if (mv<=-th and c<v) else 0)
        if mode=='randall': side=int(rg.choice([-1,1]))
        if not side: continue
        if mode=='rand': side=int(rg.choice([-1,1]))
        e=g.open.iloc[i]; s=stopk*atr; st=e-side*s; tg=e+side*tgtR*s; ex=None; xt=len(g)-1
        H=g.high.values; L=g.low.values
        for j in range(i,len(g)):
            if (side>0 and L[j]<=st) or (side<0 and H[j]>=st): ex=st; xt=j; break
            if (side>0 and H[j]>=tg) or (side<0 and L[j]<=tg): ex=tg; xt=j; break
        if ex is None: ex=g.close.iloc[-1]
        out.append(dict(d=d,y=d.year,side=side,R=(side*(ex-e)-COST)/s,stop=s,xt=g.index[xt].strftime('%H:%M')))
    return pd.DataFrame(out)
def sim(T, starts, risk=750, maxn=2, ladder=None):
    res=[]
    for s in starts:
        k=D.index(s); bal,hic,floor=50000,50000,48000; out='TIMEOUT'
        for d in D[k:k+10]:
            for R in T.get(d,[])[:maxn]:
                rr=risk
                if ladder: rr=ladder(bal)
                r=min(rr, bal-floor-150)
                if r<50: break
                bal+=R*r
                if R<0: break
            if bal<=floor: out='BREACH'; break
            if bal-50000>=3000: out='PASS'; break
            hic=max(hic,bal); floor=max(floor,min(hic-2000,50100))
        res.append(out)
    s=pd.Series(res).value_counts(normalize=True); return s.get('PASS',0), s.get('BREACH',0)
def comb(*dfs):
    t=pd.concat([df.assign(k=i) for i,df in enumerate(dfs)]); return {d:g.sort_values('k').R.tolist() for d,g in t.groupby('d')}
