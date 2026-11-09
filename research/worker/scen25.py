import sys; sys.path.insert(0,'/home/claude/work')
import pandas as pd, numpy as np
from trend import run, days, D, rng, cl
A=run(at='10:30',th=0.004,tgtR=2).set_index('d').R; B=run(at='11:00',th=0.0,tgtR=3).set_index('d').R
rows=[]
for k,d in enumerate(D):
    if k<60: continue
    g=days[d]; o=g.open.iloc[0]; c=g.close.iloc[-1]; pc=cl[D[k-1]]
    atr=np.mean([rng[p] for p in D[k-10:k]]); atr60=np.mean([rng[p] for p in D[k-60:k]])
    rets=[cl[D[j]]/cl[D[j-1]]-1 for j in range(k-3,k)]
    rows.append(dict(d=d,gap=o/pc-1,o2c=c/o-1,crash=min(rets)<=-0.03,vr=atr/atr60,A=A.get(d,0.0),B=B.get(d,0.0),hasA=d in A.index,hasB=d in B.index))
X=pd.DataFrame(rows)
gb=lambda x: 'G1 gap down >1%' if x<=-0.01 else 'G2 gap down 0.3-1%' if x<=-0.003 else 'G3 flat open' if x<0.003 else 'G4 gap up 0.3-1%' if x<0.01 else 'G5 gap up >1%'
sb=lambda x: 'S1 strong down day' if x<=-0.01 else 'S2 mild down' if x<=-0.003 else 'S3 chop/flat' if x<0.003 else 'S4 mild up' if x<0.01 else 'S5 strong up day'
X['g']=X.gap.map(gb); X['s']=X.o2c.map(sb); X['v2']=X.A+X.B
an=X[(X.crash)&(X.vr>=1.3)]
def tab(df):
    t=df.groupby(['g','s']).agg(n=('d','size'),v2R=('v2','mean'),lossd=('v2',lambda z:100*(z<-0.5).mean()),traded=('hasA',lambda z:100*z.mean()))
    t['freq%']=100*t.n/len(df); return t
ta=tab(X); tn=tab(an)
out=ta.join(tn,rsuffix='_post').fillna(0)
out['usd_day']=(out.v2R*750).round(0); out['usd_post']=(out.v2R_post*750).round(0)
print('all days',len(X),' post-crash analog days',len(an))
print(out[['freq%','n','v2R','usd_day','lossd','freq%_post','n_post','v2R_post','usd_post']].round(2).to_string())
print('\nTOTAL v2 R/day all %.3f analog %.3f'%(X.v2.mean(),an.v2.mean()))
out.to_csv('scen25.csv')
