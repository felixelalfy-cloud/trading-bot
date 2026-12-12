"""13 Dec 2026 (worker): dividend-increase drift. Fixed in advance: on the ex-date of a dividend that is >= 10% above the previous
regular dividend (and previous one > 0, gap between ex-dates 60-120 days = quarterly payer), buy at that close, hold 40d.
Edge = 40d excess vs SPY minus the stock's any-day 40d excess. 346 large caps. Pass = > 0 in all 3 periods, pooled t >= 2.
(Ex-date is after the announcement, so this tests the slower drift a daily-close engine could still catch.)"""
import yfinance as yf, pandas as pd, numpy as np
from concurrent.futures import ThreadPoolExecutor
C=pd.read_pickle('/tmp/claude-0/pead_oc.pkl')['Close']; spy=C['SPY']; names=[c for c in C.columns if c!='SPY']
def dv(s):
    try: return s,yf.Ticker(s).dividends
    except Exception: return s,pd.Series(dtype=float)
with ThreadPoolExecutor(8) as ex: res=list(ex.map(dv,names))
H=40; fwd=(C.shift(-H)/C-1).sub(spy.shift(-H)/spy-1,axis=0); base={s:fwd[s].mean() for s in names}
rows=[]
for s,d in res:
    if len(d)<3: continue
    d.index=pd.to_datetime(d.index).tz_localize(None).normalize()
    gap=d.index.to_series().diff().dt.days; prev=d.shift(1)
    sel=(d>=1.10*prev)&(prev>0)&gap.between(60,120)&(gap.shift(1).between(60,120))
    for day in d.index[sel]:
        if day<C.index[0] or day>C.index[-H-1]: continue
        i=C.index.searchsorted(day); v=fwd[s].iloc[i]
        if np.isfinite(v): rows.append(dict(sym=s,day=C.index[i],edge=(v-base[s])*100,x40=v*100))
E=pd.DataFrame(rows); E['per']=pd.cut(E.day.dt.year,[2000,2012,2019,2030],labels=['04-12','13-19','20-26'])
out=E.groupby('per',observed=True).agg(n=('edge','size'),x40=('x40','mean'),edge=('edge','mean'),sd=('edge','std')).reset_index(); out['t']=out.edge/out.sd*np.sqrt(out.n)
m=E.groupby(E.day.dt.to_period('M')).edge.mean()
tot=f"pooled n {len(E)}, edge {E.edge.mean():.2f}%, t {E.edge.mean()/E.edge.std()*np.sqrt(len(E)):.2f}; month-clustered t {m.mean()/m.std()*np.sqrt(len(m)):.2f}"
print(out.round(2).to_string()); print(tot)
open('m3_divup_drift.md','w').write('# Dividend-increase drift on 346 large caps (13 Dec 2026)\n\n'+out.round(2).to_markdown(index=False)+'\n\n'+tot+'\n')
