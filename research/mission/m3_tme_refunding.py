"""13 Dec 2026 (worker): is the month-end bond window bigger in Treasury refunding months (Feb/May/Aug/Nov: big new coupon issues ->
bigger index duration extension)? Theory-first test, TLT/IEF/AGG, 2003-15 / 2016-26. Only a sizing question for tme."""
import yfinance as yf, pandas as pd, numpy as np
px=yf.download(['TLT','IEF','AGG'],start='2002-08-01',auto_adjust=True,progress=False)['Close']
rows=[]
for s in px:
    r=px[s].pct_change().dropna(); idx=r.index; ym=idx.to_period('M')
    rk=pd.Series(1,index=idx).groupby(ym).cumsum(); n=pd.Series(1,index=idx).groupby(ym).transform('sum'); w=(n-rk)<3
    W=(r[w]).groupby(ym[w]).sum(); ref=W.index.month.isin([2,5,8,11])
    for per,(a,b) in {'03-15':('2003','2015'),'16-26':('2016','2026')}.items():
        x=W[(W.index.year>=int(a))&(W.index.year<=int(b))]; rf=x.index.month.isin([2,5,8,11])
        t=(x[rf].mean()-x[~rf].mean())/np.sqrt(x[rf].var()/rf.sum()+x[~rf].var()/(~rf).sum())
        rows.append(dict(sym=s,per=per,refunding_bp=round(x[rf].mean()*1e4,1),other_bp=round(x[~rf].mean()*1e4,1),diff_t=round(t,2),n_ref=int(rf.sum())))
R=pd.DataFrame(rows); print(R.to_string())
open('m3_tme_refunding.md','w').write('# tme window: refunding months vs others (3-day sum, bp) (13 Dec 2026)\n\n'+R.to_markdown(index=False)+'\n')
