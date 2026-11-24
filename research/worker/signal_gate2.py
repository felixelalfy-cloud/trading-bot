import sys; sys.path.insert(0,'research/worker')
from signal_gate import *
h=run(load_hf())
h['y']=pd.to_datetime(h.day).dt.year
for s in ['ORB30','TREND11']:
    for w in [True,False]:
        g=h[(h.setup==s)&(h.withgap==w)]; y=g.groupby('y').R.mean(); m=g.R.mean(); t=m/(g.R.std()/np.sqrt(len(g)))
        print(s,'with' if w else 'against',f'n{len(g)} {m:+.3f}R t{t:+.1f} yrs+ {(y>0).sum()}/11  15-20 {g[g.y<=2020].R.mean():+.2f} 21-25 {g[g.y>2020].R.mean():+.2f}')
# combined: both setups, only with gap, per-day R
for nm,sub in [('all',h),('with gap only',h[h.withgap])]:
    d=sub.groupby('day').R.sum(); print(nm,'days',len(d),'avg day R',round(d.mean(),3),'total',round(d.sum(),1),'worst',round(d.min(),2))
