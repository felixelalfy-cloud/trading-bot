"""13 Dec 2026 (worker): month-START bond weakness (idea from the tme placebo, so tested on other ETFs and periods).
Return days 1-3 of each month vs other days (month-end window excluded from 'other'). Short version: short 0.5 next to nothing.
IEF/AGG/BND/TIP/LQD (+TLT for reference), 2003-07 (where data) / 2008-15 / 2016-26."""
import yfinance as yf, pandas as pd, numpy as np
from lib import stats
S=['TLT','IEF','AGG','BND','TIP','LQD']
px=yf.download(S,start='2002-08-01',auto_adjust=True,progress=False)['Close']
rows=[]
for s in S:
    r=px[s].pct_change().dropna(); idx=r.index; ym=idx.to_period('M')
    rk=pd.Series(1,index=idx).groupby(ym).cumsum(); n=pd.Series(1,index=idx).groupby(ym).transform('sum')
    st=rk<=3; me=(n-rk)<3
    for per,(a,b) in {'03-07':('2003','2007'),'08-15':('2008','2015'),'16-26':('2016','2026')}.items():
        rr=r[a:b]
        if len(rr)<200: continue
        x=rr[st[a:b]]; y=rr[~st[a:b]&~me[a:b]]
        t=(x.mean()-y.mean())/np.sqrt(x.var()/len(x)+y.var()/len(y))
        rows.append(dict(sym=s,per=per,start_bp=round(x.mean()*1e4,1),other_bp=round(y.mean()*1e4,1),diff_t=round(t,2)))
R=pd.DataFrame(rows); print(R.to_string())
open('m3_bond_monthstart.md','w').write('# Month-start (days 1-3) bond returns (13 Dec 2026)\n\n'+R.to_markdown(index=False)+'\n')
