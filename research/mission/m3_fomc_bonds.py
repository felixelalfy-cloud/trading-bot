"""13 Dec 2026 (worker): FOMC day in bonds/gold. Fixed in advance: return on the FOMC decision day (close before -> close of day)
for TLT/IEF/GLD vs other days, 2005-11 / 2012-19 / 2020-26 (the equity FOMC drift faded after 2011)."""
import yfinance as yf, pandas as pd, numpy as np
F=pd.to_datetime(pd.read_csv('fomc_dates.csv').iloc[:,0])
px=yf.download(['TLT','IEF','GLD'],start='2004-12-01',auto_adjust=True,progress=False)['Close']
rows=[]
for s in px:
    r=px[s].pct_change().dropna(); f=r.index.isin(F)
    for per,(a,b) in {'05-11':('2005','2011'),'12-19':('2012','2019'),'20-26':('2020','2026')}.items():
        rr=r[a:b]; ff=pd.Series(f,index=r.index)[a:b]; x=rr[ff]; y=rr[~ff]
        t=(x.mean()-y.mean())/np.sqrt(x.var()/len(x)+y.var()/len(y))
        rows.append(dict(sym=s,per=per,n=len(x),fomc_bp=round(x.mean()*1e4,1),other_bp=round(y.mean()*1e4,1),diff_t=round(t,2)))
R=pd.DataFrame(rows); print(R.to_string())
open('m3_fomc_bonds.md','w').write('# FOMC day in TLT/IEF/GLD (13 Dec 2026)\n\n'+R.to_markdown(index=False)+'\n')
