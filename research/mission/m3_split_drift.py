"""13 Dec 2026 (worker): post-split drift (Ikenberry 1996) on the 346 PEAD large caps. Fixed in advance: buy at the close of the
split ex-date (ratio > 1, forward splits only), hold 40 trading days; 40d excess vs SPY minus the same stock's any-day 40d excess
(survivorship baseline, as in pead_surv). Periods 2004-12 / 2013-19 / 2020-26. Pass = edge > 0 in all 3 and pooled t >= 2."""
import yfinance as yf, pandas as pd, numpy as np
from concurrent.futures import ThreadPoolExecutor
C=pd.read_pickle('/tmp/claude-0/pead_oc.pkl')['Close']; spy=C['SPY']
names=[c for c in C.columns if c!='SPY']
def sp(s):
    try: x=yf.Ticker(s).splits; return s,x[x>1]
    except Exception: return s,pd.Series(dtype=float)
with ThreadPoolExecutor(8) as ex: res=list(ex.map(sp,names))
H=40; fwd=(C.shift(-H)/C-1).sub(spy.shift(-H)/spy-1,axis=0)
base={s:fwd[s].mean() for s in names}
rows=[]
for s,x in res:
    for d,ratio in x.items():
        d=pd.Timestamp(d).tz_localize(None).normalize()
        if d<C.index[0] or d>C.index[-H-1]: continue
        i=C.index.searchsorted(d); dd=C.index[i]
        v=fwd[s].iloc[i]
        if np.isfinite(v): rows.append(dict(sym=s,day=dd,ratio=ratio,x40=v*100,edge=(v-base[s])*100))
E=pd.DataFrame(rows); E['per']=pd.cut(E.day.dt.year,[2000,2012,2019,2030],labels=['04-12','13-19','20-26'])
out=E.groupby('per',observed=True).agg(n=('edge','size'),x40=('x40','mean'),edge=('edge','mean'),sd=('edge','std')).reset_index()
out['t']=out.edge/out.sd*np.sqrt(out.n)
tot=f"pooled n {len(E)}, edge {E.edge.mean():.2f}%, t {E.edge.mean()/E.edge.std()*np.sqrt(len(E)):.2f}; month-clustered t {(lambda m:m.mean()/m.std()*np.sqrt(len(m)))(E.groupby(E.day.dt.to_period('M')).edge.mean()):.2f}"
print(out.round(2).to_string()); print(tot)
open('m3_split_drift.md','w').write('# Post-split drift on 346 large caps (13 Dec 2026)\n\n'+out.round(2).to_markdown(index=False)+'\n\n'+tot+'\n')
