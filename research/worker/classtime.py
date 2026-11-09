# Can the eval entries move BEFORE his 16:00 Berlin classes (09:55/10:00 NY) with brackets, without losing pass rate?
import sys; sys.path.insert(0,'/home/claude/trading-bot/research/worker'); sys.path.insert(0,'/home/claude/work')
from t2 import run, sim, D
import pandas as pd, numpy as np
from q3 import simreal, A0, B0
starts=D[60:-10]; e=[d for d in starts if d.year<=2020]; l=[d for d in starts if d.year>2020]
def T_of(df): 
    T={}
    for r in df.itertuples(): T.setdefault(r.d,[]).append(r.R)
    return T
def rep(nm,df):
    T=T_of(df); yr=df.groupby('y').R.mean()
    print('%-34s n=%4d meanR %+.3f yrs+ %2d/%d  15-20 %+.3f 21-25 %+.3f | pass all %s 15-20 %s 21-25 %s'%(nm,len(df),df.R.mean(),(yr>0).sum(),len(yr),
          df[df.y<=2020].R.mean(),df[df.y>2020].R.mean(),sim(T,starts,maxn=1),sim(T,e,maxn=1),sim(T,l,maxn=1)))
print('BASELINE v2 real (A 10:30 + B 11:00):',simreal(A0,B0,starts),simreal(A0,B0,e),simreal(A0,B0,l))
for at in ['09:50','09:55','10:00']:
    for th in [0.0,0.002,0.003,0.004]:
        for tg in [2,3]:
            rep(f'{at} th{th} tgt{tg}R',run(at,th,0.25,tg))
for sd in range(3):
    rep(f'RANDOM 09:55 th0 tgt3 seed{sd}',run('09:55',0.0,0.25,3,mode='rand',seed=sd))
