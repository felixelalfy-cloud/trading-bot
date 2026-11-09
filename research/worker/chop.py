# Can we tell a chop day at entry time (10:30 / 11:00 NY) and skip it?
import sys; sys.path.insert(0,'/home/claude/trading-bot/research/worker'); sys.path.insert(0,'/home/claude/work')
import pandas as pd, numpy as np
from t2 import run, D
from trend import days, rng, cl, vwap
def feats(at):
    out={}
    for k,d in enumerate(D):
        if k<60: continue
        g=days[d]; t=list(g.index.strftime('%H:%M'))
        if at not in t: continue
        i=t.index(at); h=g.iloc[:i]; atr=np.mean([rng[p] for p in D[k-10:k]])
        v=vwap(h); c=h.close.values; o=h.open.iloc[0]
        er=abs(c[-1]-o)/max(np.abs(np.diff(np.r_[o,c])).sum(),1e-9)
        side=np.sign(c-v.values); vx=int((np.diff(side)!=0).sum())
        out[d]=dict(er=er,vx=vx,dv=abs(c[-1]-v.iloc[-1])/atr,rr=(h.high.max()-h.low.min())/atr,
                    gap=(o/cl[D[k-1]]-1), mv=c[-1]/o-1, vr=atr/np.mean([rng[p] for p in D[k-60:k]]))
    return pd.DataFrame(out).T
FA=feats('10:30'); FB=feats('11:00')
A=run('10:30',0.004,0.25,2).set_index('d'); B=run('11:00',0.0,0.25,3).set_index('d')
A=A.join(FA); B=B.join(FB)
for df in (A,B):
    df['gap_with']=np.sign(df.gap)*df.side   # gap in trade direction
pd.to_pickle((A,B,FA,FB),'/home/claude/work/chop.pkl')
for nm,df in [('TREND-A',A),('TREND11',B)]:
    print('\n=====',nm,'n',len(df),'meanR %.3f'%df.R.mean())
    for f in ['er','vx','dv','rr','vr']:
        q=pd.qcut(df[f].astype(float).rank(method='first'),4,labels=False)
        tab=df.groupby(q).agg(lo=(f,'min'),hi=(f,'max'),n=('R','size'),R=('R','mean'))
        e=df[df.y<=2020].groupby(q[df.y<=2020]).R.mean(); l=df[df.y>2020].groupby(q[df.y>2020]).R.mean()
        tab['R15_20']=e; tab['R21_25']=l
        print(f); print(tab.round(3).to_string())
    print('gap_with'); print(df.groupby(df.gap_with).R.agg(['count','mean']).round(3))
