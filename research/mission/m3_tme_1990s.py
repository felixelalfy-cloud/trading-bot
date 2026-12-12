"""13 Dec 2026 (worker): tme on a truly unseen period before TLT existed: Vanguard Long-Term Treasury fund VUSTX (daily NAV,
1986+) and Vanguard Intermediate Treasury VFITX. Same fixed window (last 3 trading days). 1987-1994 / 1995-2002 / (2003-26 check)."""
import yfinance as yf, pandas as pd, numpy as np
from lib import stats
rows=[]
for s in ['VUSTX','VFITX']:
    c=yf.download(s,start='1986-01-01',auto_adjust=True,progress=False)['Close'].squeeze().dropna()
    r=c.pct_change().dropna(); r=r[r.abs()<0.2]; idx=r.index; ym=idx.to_period('M')
    rk=pd.Series(1,index=idx).groupby(ym).cumsum(); n=pd.Series(1,index=idx).groupby(ym).transform('sum'); w=(n-rk)<3
    for per,(a,b) in {'87-94':('1987','1994'),'95-02':('1995','2002'),'03-15':('2003','2015'),'16-26':('2016','2026')}.items():
        rr=r[a:b]
        if len(rr)<500: continue
        x=rr[w[a:b]]; y=rr[~w[a:b]]; t=(x.mean()-y.mean())/np.sqrt(x.var()/len(x)+y.var()/len(y))
        sl=(rr*w[a:b]); yrs=sl.groupby(sl.index.year).sum()
        rows.append(dict(sym=s,per=per,start=str(c.index[0].date()),win_bp=round(x.mean()*1e4,1),other_bp=round(y.mean()*1e4,1),diff_t=round(t,2),alone_sharpe=stats(sl)['sharpe'],years_pos=f"{(yrs>0).sum()}/{len(yrs)}"))
R=pd.DataFrame(rows); print(R.to_string())
open('m3_tme_1990s.md','w').write('# tme on Vanguard Treasury funds incl. 1987-2002 (13 Dec 2026)\n\nNote: mutual-fund NAV, not tradable intraday; tests the effect, not execution.\n\n'+R.to_markdown(index=False)+'\n')
