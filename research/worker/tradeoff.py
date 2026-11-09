import sys; sys.path.insert(0,'/home/claude/trading-bot/research/worker'); sys.path.insert(0,'/home/claude/work')
import pandas as pd, numpy as np
from q3 import simreal
from t2 import D
from trend import days, cl
A,B,FA,FB=pd.read_pickle('chop.pkl')
Ar=A.reset_index().rename(columns={'index':'d'}); Br=B.reset_index().rename(columns={'index':'d'})
starts=D[60:-10]; l=[d for d in starts if d.year>2020]
rows=[]
for k,d in enumerate(D):
    if k<60: continue
    g=days[d]; o=g.open.iloc[0]; rows.append(dict(d=d,gap=o/cl[D[k-1]]-1,o2c=g.close.iloc[-1]/o-1))
S=pd.DataFrame(rows).set_index('d'); chopd=S[(S.gap.abs()<0.003)&(S.o2c.abs()<0.003)].index
def daily(a,b):
    a=a.set_index('d').R; b=b.set_index('d').R
    v=a.reindex(S.index).fillna(0)+np.where(a.reindex(S.index).fillna(0)<0,0,b.reindex(S.index).fillna(0))
    return pd.Series(v,index=S.index)
V={'v2 (now)':(Ar,Br),
   'A er>=.36':(Ar[Ar.er>=.36],Br),
   'B er>=.14 (drop worst 25%)':(Ar,Br[Br.er>=.14]),
   'B er>=.20':(Ar,Br[Br.er>=.2]),
   'A er>=.36 + B er>=.14':(Ar[Ar.er>=.36],Br[Br.er>=.14]),
   'B vx<=3 (<=3 VWAP crosses)':(Ar,Br[Br.vx<=3]),
   'B with gap dir':(Ar,Br[Br.gap_with>0]),
   'A er>=.36 + B vx<=3':(Ar[Ar.er>=.36],Br[Br.vx<=3]),
   'no B':(Ar,Br.iloc[:0])}
for nm,(a,b) in V.items():
    v=daily(a,b); p=simreal(a,b,starts); pl=simreal(a,b,l)
    print('%-30s pass %.3f breach %.3f (21-25 %.3f) | avg day %+.3fR | chop day %+.3fR ($%+.0f) | worst-25%% days %+.2fR'%(nm,p[0],p[1],pl[0],v.mean(),v[chopd].mean(),750*v[chopd].mean(),v[v<=v.quantile(.25)].mean()))
print('--- neighbours')
for kx in [2,3,4,5]:
    for ta in [0.3,0.36,0.42]:
        a,b=Ar[Ar.er>=ta],Br[Br.vx<=kx]; v=daily(a,b); p=simreal(a,b,starts); pe=simreal(a,b,[d for d in starts if d.year<=2020]); pl=simreal(a,b,l)
        print('NB erA>=%.2f vxB<=%d pass %.3f/%.3f 15-20 %.3f 21-25 %.3f chop $%+.0f'%(ta,kx,p[0],p[1],pe[0],pl[0],750*v[chopd].mean()))
