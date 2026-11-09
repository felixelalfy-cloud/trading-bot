# Are 8:30 ET data-release mornings (CPI, jobs, PPI...) different for plan v3s? Proxy: size of the 8:30-8:45 ET move.
import sys; sys.path.insert(0,'/home/claude/work'); sys.path.insert(0,'/home/claude/trading-bot/research/worker')
import pandas as pd, numpy as np, glob
from trend import D, rng
A,B,FA,FB=pd.read_pickle('chop.pkl')
m=[]
for f in sorted(glob.glob('/home/claude/data/NQ_1min_*.parquet')):
    x=pd.read_parquet(f)
    ts=x.index if isinstance(x.index,pd.DatetimeIndex) else pd.to_datetime(x[x.columns[0]])
    if not isinstance(x.index,pd.DatetimeIndex): x=x.set_index(ts)
    if x.index.tz is None: x.index=x.index.tz_localize('UTC')
    x.index=x.index.tz_convert('America/New_York'); x.columns=[c.lower() for c in x.columns]
    w=x.between_time('08:30','08:44')
    m.append(w.groupby(w.index.date).agg(h=('high','max'),l=('low','min')))
M=pd.concat(m); M=M[~M.index.duplicated()]
rows=[]
for k,d in enumerate(D):
    if k<60 or d not in M.index: continue
    atr=np.mean([rng[p] for p in D[k-10:k]]); s=(M.loc[d,'h']-M.loc[d,'l'])/atr
    a=A.R.get(d,np.nan) if (d in A.index and A.loc[d,'vx']<=2) else np.nan
    b=B.R.get(d,np.nan) if (d in B.index and B.loc[d,'vx']<=4) else np.nan
    rows.append(dict(d=d,y=d.year,s=s,a=a,b=b,rngday=rng[d]/atr))
S=pd.DataFrame(rows); q=S.s.quantile(0.85); S['news']=S.s>=q
for nm,g in S.groupby('news'):
    print(('8:30-SHOCK days (top 15%)' if nm else 'normal days').ljust(26),'n',len(g),
          'TREND-A n %d R %+.3f | TREND11 n %d R %+.3f | day range %.2fx ATR'%(g.a.notna().sum(),g.a.mean(),g.b.notna().sum(),g.b.mean(),g.rngday.mean()))
    print('   by half: A', g[g.y<=2020].a.mean().round(3), g[g.y>2020].a.mean().round(3),' B',g[g.y<=2020].b.mean().round(3), g[g.y>2020].b.mean().round(3))
