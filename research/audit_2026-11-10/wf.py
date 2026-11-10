import engine, pandas as pd, numpy as np, itertools
res={}
for sk in (0.2,0.25,0.33):
    for tg in (2.0,3.0):
        T,D=engine.build(th=0.0, stopk=sk, tgtA=tg, tgtB=tg, maxxA=99, maxxB=99)
        res[(sk,tg)]=T[T.s=='A'].copy()
pd.to_pickle(res,'wf.pkl')
cands=[]
for (sk,tg),q in res.items():
    for th in (0.002,0.003,0.004,0.005,0.006):
        for mx in (2,99):
            cands.append(((sk,tg,th,mx), q[(q.mv.abs()>=th)&(q.x<=mx)]))
print('grid cells',len(cands))
full=pd.Series({k:q.R.mean() for k,q in cands}); print('share of grid cells with positive full-sample mean R: %.0f%%'%(100*(full>0).mean()), 'median %.3f'%full.median(), 'min %.3f max %.3f'%(full.min(),full.max()))
oos=[]
for Y in range(2018,2026):
    best=None
    for k,q in cands:
        tr=q[q.y<Y]
        if len(tr)<100: continue
        m=tr.R.mean()
        if best is None or m>best[0]: best=(m,k,q)
    te=best[2][best[2].y==Y]; oos.append(te.assign(sel=str(best[1]))); print(Y,'picked',best[1],'in-sample %.3f'%best[0],'-> OOS n=%d meanR %+.3f'%(len(te),te.R.mean()))
o=pd.concat(oos); print('WALK-FORWARD OOS 2018-2025: n=%d meanR %+.3f t=%.2f win%% %.1f'%(len(o),o.R.mean(),o.R.mean()/(o.R.std()/np.sqrt(len(o))),100*(o.R>0).mean()))
# fixed v3s params on same years for comparison
q=dict(cands)[(0.25,2.0,0.004,2)]; q=q[q.y>=2018]; print('fixed v3s TREND-A 2018-2025: n=%d meanR %+.3f'%(len(q),q.R.mean()))
# long vs short, and gross (no cost) check
T=pd.read_pickle('T.pkl'); a=T[(T.s=='A')&T.ok]
print('A long n=%d R %+.3f | short n=%d R %+.3f'%((a.side>0).sum(),a[a.side>0].R.mean(),(a.side<0).sum(),a[a.side<0].R.mean()))
print('cost per trade in R (median) 2015-17: %.3f, 2023-25: %.3f'%((1.45/a[a.y<=2017].stop).median(),(1.45/a[a.y>=2023].stop).median()))
# bootstrap CI for mean R of A (v3s)
rg=np.random.default_rng(1); bs=[rg.choice(a.R.values,len(a)).mean() for _ in range(5000)]; print('A v3s meanR 95%% CI %.3f..%.3f'%tuple(np.percentile(bs,[2.5,97.5])))
