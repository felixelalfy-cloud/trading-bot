"""13 Dec 2026 (worker): month-end last-3-day window on non-bond assets (should be ~0 if the tme effect is bond-index flow):
SPY, QQQ, IWM, GLD, UUP, DBC, VNQ, EFA. 2005-15 / 2016-26."""
import yfinance as yf, pandas as pd, numpy as np
S=['SPY','QQQ','IWM','GLD','UUP','DBC','VNQ','EFA']
px=yf.download(S,start='2004-12-01',auto_adjust=True,progress=False)['Close']
rows=[]
for s in S:
    r=px[s].pct_change().dropna(); idx=r.index; ym=idx.to_period('M')
    rk=pd.Series(1,index=idx).groupby(ym).cumsum(); n=pd.Series(1,index=idx).groupby(ym).transform('sum'); w=(n-rk)<3
    for per,(a,b) in {'05-15':('2005','2015'),'16-26':('2016','2026')}.items():
        rr=r[a:b]; x=rr[w[a:b]]; y=rr[~w[a:b]]
        t=(x.mean()-y.mean())/np.sqrt(x.var()/len(x)+y.var()/len(y))
        rows.append(dict(sym=s,per=per,win_bp=round(x.mean()*1e4,1),other_bp=round(y.mean()*1e4,1),diff_t=round(t,2)))
R=pd.DataFrame(rows); print(R.to_string())
open('m3_monthend_cross.md','w').write('# Last-3-day window on non-bond assets (13 Dec 2026)\n\n'+R.to_markdown(index=False)+'\n')
