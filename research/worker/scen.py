import sys; sys.path.insert(0,'/home/claude/trading-bot/research/worker')
import pandas as pd, numpy as np
from trend import run, days, D, rng, cl
A=run(at='10:30',th=0.004,tgtR=2).set_index('d').R
B=run(at='11:00',th=0.0,tgtR=3)
B=B.set_index('d')
rows=[]
for k,d in enumerate(D):
    if k<60: continue
    g=days[d]; o=g.open.iloc[0]; c=g.close.iloc[-1]; pc=cl[D[k-1]]
    atr=np.mean([rng[p] for p in D[k-10:k]]); atr60=np.mean([rng[p] for p in D[k-60:k]])
    rets=[cl[D[j]]/cl[D[j-1]]-1 for j in range(k-3,k)]
    gap=o/pc-1; o2c=c/o-1; r=(g.high.max()-g.low.min())
    t=g.index.strftime('%H:%M'); m=g[t<'11:30']; aft=g[t>='11:30']
    morn=m.close.iloc[-1]/o-1; late=c/m.close.iloc[-1]-1
    rows.append(dict(d=d,gap=gap,o2c=o2c,rr=r/atr,vr=atr/atr60,crash=min(rets)<=-0.03,morn=morn,late=late,
      A=A.get(d,0.0),B=B.R.get(d,0.0) if d in B.index else 0.0, sideA=0))
X=pd.DataFrame(rows)
def lab(r):
    if abs(r.o2c)>=0.03: return '10 extreme trend day (|open->close| >= 3%)'
    if r.gap<=-0.01 and r.o2c<0: return '1 big gap down, keeps falling'
    if r.gap<=-0.01 and r.o2c>=0: return '2 big gap down, buyers step in (V)'
    if r.gap>=0.01 and r.o2c>0: return '5 big gap up, keeps rising'
    if r.gap>=0.01 and r.o2c<=0: return '6 big gap up, fades'
    if r.rr<0.6: return '8 quiet small-range day'
    if np.sign(r.morn)!=np.sign(r.late) and abs(r.morn)>0.006 and abs(r.late)>0.006: return '9 morning move then reversal'
    if r.o2c<=-0.007: return '3 flat open, trends down'
    if r.o2c>=0.007: return '4 flat open, trends up'
    return '7 chop / no direction'
X['sc']=X.apply(lab,axis=1)
an=X[(X.crash)&(X.vr>=1.3)]
print('analog days (a -3% day in prior 3 sessions, vol ratio>=1.3):',len(an),' all days',len(X))
for nm,df in [('ANALOG',an),('ALL',X)]:
    s=df.groupby('sc').agg(n=('d','size'),A=('A','mean'),B=('B','mean'))
    s['freq%']=(100*s.n/len(df)).round(0); s['v2_R']=(df.groupby('sc').apply(lambda z:(z.A+z.B).mean())).round(2)
    s['lossday%']=(df.groupby('sc').apply(lambda z:100*((z.A+z.B)<-0.5).mean())).round(0)
    print('\n',nm); print(s[['n','freq%','A','B','v2_R','lossday%']].round(2).to_string())
an.to_pickle('/tmp/an.pkl'); X.to_pickle('/tmp/X.pkl')
