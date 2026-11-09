# Analog (nearest-neighbour) model: at checkpoint t, find the K most similar past days and look at what happened next.
# Honest test: fit on 2015-2020, evaluate on 2021-2025 (and Aug-Nov 2026 fresh). Targets: rest-of-day direction, rest-of-day range.
import sys; sys.path.insert(0,'/home/claude/work')
import pandas as pd, numpy as np
from trend import days, D, rng, cl, vwap
CK=['10:00','10:30','11:00','12:00']
def feats(g, k, at):
    t=list(g.index.strftime('%H:%M')); i=t.index(at); h=g.iloc[:i]
    atr=np.mean([rng[p] for p in D[k-10:k]]); o=h.open.iloc[0]; c=h.close.values; v=vwap(h).values
    sd=np.sign(c-v); sd=sd[sd!=0]
    return dict(gap=(o-cl[D[k-1]])/atr, mv=(c[-1]-o)/atr, er=abs(c[-1]-o)/max(np.abs(np.diff(np.r_[o,c])).sum(),1e-9),
                vx=float((np.diff(sd)!=0).sum()), rr=(h.high.max()-h.low.min())/atr, dv=(c[-1]-v[-1])/atr,
                prev=(cl[D[k-1]]-cl[D[k-2]])/atr, vr=atr/np.mean([rng[p] for p in D[k-60:k]]),
                # outcomes
                fwd=(g.close.iloc[-1]-g.open.iloc[i])/atr, up=(g.high.iloc[i:].max()-g.open.iloc[i])/atr, dn=(g.open.iloc[i]-g.low.iloc[i:].min())/atr)
rows=[]
for k,d in enumerate(D):
    if k<60: continue
    g=days[d]
    if len(g)<75: continue
    for at in CK:
        f=feats(g,k,at); f.update(d=d,y=d.year,ck=at); rows.append(f)
X=pd.DataFrame(rows); X.to_pickle('analog.pkl')
FE=['gap','mv','er','vx','rr','dv','prev','vr']
def knn(train, test, K=100):
    mu=train[FE].mean(); sdv=train[FE].std()
    A=((train[FE]-mu)/sdv).values; B=((test[FE]-mu)/sdv).values
    out=[]
    for b in B:
        dd=((A-b)**2).sum(1); idx=np.argpartition(dd,K)[:K]; nb=train.iloc[idx]
        out.append((nb.fwd.mean(), (nb.fwd>0).mean(), nb.up.mean()+nb.dn.mean()))
    return np.array(out)
for at in CK:
    tr=X[(X.ck==at)&(X.y<=2020)]; te=X[(X.ck==at)&(X.y>2020)]
    P=knn(tr,te)
    pred_dir=np.sign(P[:,0]); hit=(pred_dir==np.sign(te.fwd.values)).mean()
    strong=np.abs(P[:,1]-0.5)>=0.1; hit_s=(pred_dir[strong]==np.sign(te.fwd.values[strong])).mean()
    ic=np.corrcoef(P[:,0],te.fwd.values)[0,1]; ic_rng=np.corrcoef(P[:,2],(te.up+te.dn).values)[0,1]
    # simple baselines
    mom=(np.sign(te.mv.values)==np.sign(te.fwd.values)).mean()
    print(f'{at}: test n={len(te)} dir hit {hit:.3f} (strong n={strong.sum()} hit {hit_s:.3f}) corr(pred,fwd) {ic:+.3f} | momentum-sign hit {mom:.3f} | range forecast corr {ic_rng:.2f}')
