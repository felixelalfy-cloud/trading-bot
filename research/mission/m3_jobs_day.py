"""13 Dec 2026 (worker): macro-announcement premium (Savor-Wilson 2013) on jobs-report days. Approximation fixed in advance:
jobs day = first Friday of the month (true for most months; misses a few shifted releases). Return on that day vs other days
for SPY/QQQ/TLT/IEF. 2005-15 / 2016-26."""
import yfinance as yf, pandas as pd, numpy as np
px=yf.download(['SPY','QQQ','TLT','IEF'],start='2004-12-01',auto_adjust=True,progress=False)['Close']
r=px.pct_change().dropna(); idx=r.index
ff=pd.Series((idx.dayofweek==4)&(idx.day<=7),index=idx)
rows=[]
for s in r:
    for per,(a,b) in {'05-15':('2005','2015'),'16-26':('2016','2026')}.items():
        rr=r[s][a:b]; m=ff[a:b]; x=rr[m]; y=rr[~m]; t=(x.mean()-y.mean())/np.sqrt(x.var()/len(x)+y.var()/len(y))
        rows.append(dict(sym=s,per=per,n=len(x),jobs_bp=round(x.mean()*1e4,1),other_bp=round(y.mean()*1e4,1),diff_t=round(t,2)))
R=pd.DataFrame(rows); print(R.to_string())
open('m3_jobs_day.md','w').write('# Jobs-report day (first Friday) premium (13 Dec 2026)\n\n'+R.to_markdown(index=False)+'\n')
