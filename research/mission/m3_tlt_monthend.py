"""13 Dec 2026 (worker): Treasury month-end 'index extension' effect. Fixed in advance: hold TLT (and IEF) the last 3 trading
days of each month (enter close of day -4, exit at month-end close), else cash. Cost 0.03%/side. Periods 2003-08 / 2009-15 / 2016-26.
Pass = Sharpe >= 0.8 and t >= 2 in the later two periods, window-day mean > other-day mean in all 3."""
import yfinance as yf, pandas as pd, numpy as np
from lib import stats
px=yf.download(['TLT','IEF'],start='2002-08-01',auto_adjust=True,progress=False)['Close']
rows=[]
for s in ['TLT','IEF']:
    r=px[s].pct_change().dropna(); idx=r.index
    ym=idx.to_period('M'); pos=pd.Series(range(len(idx)),index=idx)
    last=pd.Series(idx,index=idx).groupby(ym).transform('max')
    rank=pd.Series(1,index=idx).groupby(ym).cumsum(); n=pd.Series(1,index=idx).groupby(ym).transform('sum')
    win=(n-rank)<3   # return days = last 3 trading days of month
    strat=r*win; entry=win&~win.shift(1,fill_value=False); strat=strat-0.0003*entry-0.0003*(win&~win.shift(-1,fill_value=False))
    for per,(a,b) in {'03-08':('2003','2008'),'09-15':('2009','2015'),'16-26':('2016','2026')}.items():
        g=strat[a:b]; w=win[a:b]; rr=r[a:b]
        st=stats(g); d1=rr[w].mean()*1e4; d0=rr[~w].mean()*1e4
        t=(rr[w].mean()-rr[~w].mean())/np.sqrt(rr[w].var()/w.sum()+rr[~w].var()/(~w).sum())
        rows.append(dict(sym=s,per=per,**st,win_bp=round(d1,1),other_bp=round(d0,1),diff_t=round(t,2)))
R=pd.DataFrame(rows); print(R.to_string())
open('m3_tlt_monthend.md','w').write('# Treasury month-end effect (last 3 days, fixed in advance; 13 Dec 2026)\n\n'+R.to_markdown(index=False)+'\n')
