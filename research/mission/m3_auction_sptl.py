"""12 Dec 2026 (worker): which ETF to short for the pre-auction sleeve in the paper engine? TLT is ROT's symbol, VGLT is tme's.
Compare TLT / SPTL / VGLT / EDV on return days -4..0 of each 30y auction (bonds only vs incl. 30y TIPS)."""
import pandas as pd, numpy as np, yfinance as yf
A=pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date)
px=yf.download(['TLT','SPTL','VGLT','EDV'],start='2007-01-01',auto_adjust=True,progress=False)['Close']
R=px.pct_change()
idx=R.index; w=pd.Series(0.0,index=idx)
for a in A:
    i=idx.searchsorted(a)
    if i<len(idx) and idx[i]==a: w.iloc[max(0,i-4):i+1]=1.0
rows=[]
for s in R:
    for per,a,b in [('2008-12','2008','2012'),('2013-19','2013','2019'),('2020-26','2020','2026')]:
        r=R[s].loc[a:b].dropna(); ww=w.reindex(r.index)
        x,y=r[ww==1],r[ww==0]
        t=(x.mean()-y.mean())/np.sqrt(x.var()/len(x)+y.var()/len(y))
        rows.append(dict(sym=s,period=per,win_bp=x.mean()*1e4,other_bp=y.mean()*1e4,diff_t=t,n=len(x)))
D=pd.DataFrame(rows).round(2); print(D.to_string())
c=R.loc['2013':].corr().round(3); print(c)
open('m3_auction_sptl.md','w').write('# Pre-auction window by long-Treasury ETF (12 Dec 2026)\n\n'+D.to_markdown(index=False)+'\n\nDaily return corr 2013-26:\n\n'+c.to_markdown()+'\n')
