"""13 Dec 2026 (worker): month-end bond window outside the US (unseen markets): BNDX (intl bonds USD-hedged, 2013+), BWX/IGOV
(intl Treasuries unhedged), EXHE.DE/EUNH.DE (EUR govt bonds on Xetra, if Yahoo has them). Same rule: last 3 trading days."""
import yfinance as yf, pandas as pd, numpy as np
S=['BNDX','BWX','IGOV','EUNH.DE','EXHE.DE','IS0L.DE']
rows=[]
for s in S:
    try:
        c=yf.download(s,start='2008-01-01',auto_adjust=True,progress=False)['Close'].squeeze().dropna()
    except Exception as e: print(s,e); continue
    if len(c)<500: print(s,'no data'); continue
    r=c.pct_change().dropna(); idx=r.index; ym=idx.to_period('M')
    rk=pd.Series(1,index=idx).groupby(ym).cumsum(); n=pd.Series(1,index=idx).groupby(ym).transform('sum'); w=(n-rk)<3
    for per,(a,b) in {'08-15':('2008','2015'),'16-26':('2016','2026')}.items():
        rr=r[a:b]
        if len(rr)<250: continue
        x=rr[w[a:b]]; y=rr[~w[a:b]]; t=(x.mean()-y.mean())/np.sqrt(x.var()/len(x)+y.var()/len(y))
        rows.append(dict(sym=s,per=per,start=str(c.index[0].date()),win_bp=round(x.mean()*1e4,1),other_bp=round(y.mean()*1e4,1),diff_t=round(t,2)))
R=pd.DataFrame(rows); print(R.to_string())
open('m3_tme_intl.md','w').write('# Month-end bond window outside the US (13 Dec 2026)\n\n'+R.to_markdown(index=False)+'\n')
