"""13 Dec 2026 (worker): mid-month coupon reinvestment flow (Treasury coupons pay on the 15th and month end). Fixed in advance:
return days with calendar date 14-17 vs other non-month-end days (last 3 trading days removed from both). TLT/IEF/AGG, 2008-15/2016-26."""
import yfinance as yf, pandas as pd, numpy as np
px=yf.download(['TLT','IEF','AGG'],start='2007-12-01',auto_adjust=True,progress=False)['Close']
rows=[]
for s in px:
    r=px[s].pct_change().dropna(); idx=r.index; ym=idx.to_period('M')
    rk=pd.Series(1,index=idx).groupby(ym).cumsum(); n=pd.Series(1,index=idx).groupby(ym).transform('sum'); me=(n-rk)<3
    mid=(idx.day>=14)&(idx.day<=17)
    for per,(a,b) in {'08-15':('2008','2015'),'16-26':('2016','2026')}.items():
        rr=r[a:b]; m=pd.Series(mid,index=idx)[a:b]; e=me[a:b]
        x=rr[m&~e]; y=rr[~m&~e]; t=(x.mean()-y.mean())/np.sqrt(x.var()/len(x)+y.var()/len(y))
        rows.append(dict(sym=s,per=per,mid_bp=round(x.mean()*1e4,1),other_bp=round(y.mean()*1e4,1),diff_t=round(t,2),n_mid=len(x)))
R=pd.DataFrame(rows); print(R.to_string())
open('m3_bond_midmonth.md','w').write('# Mid-month coupon window (14th-17th) in bond ETFs (13 Dec 2026)\n\n'+R.to_markdown(index=False)+'\n')
