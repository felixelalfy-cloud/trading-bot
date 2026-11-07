import pandas as pd, numpy as np
b=pd.read_parquet('/home/claude/data/nq5_rth.parquet')
b=b[b.index.strftime('%H:%M')<='15:55']
days={d:g for d,g in b.groupby(b.index.date) if len(g)>=70}
D=sorted(days); rng={d:days[d].high.max()-days[d].low.min() for d in D}
cl={d:days[d].close.iloc[-1] for d in D}
COSTPTS=1.5
def vwap(g):
    tp=(g.high+g.low+g.close)/3; v=g.volume.replace(0,1); return (tp*v).cumsum()/v.cumsum()
def run(at='10:30', th=0.004, stopk=0.25, tgtR=2.0, name='X', seed=None):
    out=[]; rg=np.random.default_rng(seed) if seed is not None else None
    for k,d in enumerate(D):
        if k<60: continue
        g=days[d]; t=list(g.index.strftime('%H:%M'))
        if at not in t: continue
        i=t.index(at); atr=np.mean([rng[p] for p in D[k-10:k]])
        o=g.open.iloc[0]; c=g.close.iloc[i-1]; v=vwap(g.iloc[:i]).iloc[-1]; mv=c/o-1
        side=1 if (mv>=th and c>v) else (-1 if (mv<=-th and c<v) else 0)
        if not side: continue
        if rg is not None: side=int(rg.choice([-1,1]))
        e=g.open.iloc[i]; s=stopk*atr; st=e-side*s; tg=e+side*tgtR*s; ex=None
        for j in range(i,len(g)):
            bb=g.iloc[j]
            if (side>0 and bb.low<=st) or (side<0 and bb.high>=st): ex=st; break
            if (side>0 and bb.high>=tg) or (side<0 and bb.low<=tg): ex=tg; break
        if ex is None: ex=g.close.iloc[-1]
        R=(side*(ex-e)-COSTPTS)/s
        pr=D[k-1]; prret=cl[pr]/cl[D[k-2]]-1
        atr60=np.mean([rng[p] for p in D[k-60:k]])
        out.append(dict(d=d,y=d.year,side=side,R=R,stop=s,atr=atr,vr=atr/atr60,prret=prret,lvl=atr/o))
    return pd.DataFrame(out)
if __name__=='__main__':
    for nm,kw in [('TREND-A',dict(at='10:30',th=0.004,tgtR=2)),('TREND11',dict(at='11:00',th=0.0,tgtR=3))]:
        df=run(**kw); df.to_pickle(f'/home/claude/work/{nm}.pkl')
        print(nm,len(df),'meanR %.3f'%df.R.mean(),'yrs+ %d/%d'%((df.groupby('y').R.mean()>0).sum(),df.y.nunique()))
        print(df.groupby('y').R.agg(['count','mean']).round(2).T)
