"""13 Dec 2026 (worker): does the month-end bond-index flow exist in other bond ETFs (unseen for this rule)?
Same fixed window (last 3 trading days), LQD/AGG/BND/MUB/HYG/EMB/TIP/SHY + TLT/IEF for reference; 2008-15 / 2016-26.
Expectation if it is index-extension flow: duration-heavy indexes (LQD, AGG, TIP) yes, SHY ~0, HYG weaker."""
import yfinance as yf, pandas as pd, numpy as np
S=['TLT','IEF','LQD','AGG','BND','MUB','HYG','EMB','TIP','SHY']
px=yf.download(S,start='2007-12-01',auto_adjust=True,progress=False)['Close']
rows=[]
for s in S:
    r=px[s].pct_change().dropna(); idx=r.index; ym=idx.to_period('M')
    rk=pd.Series(1,index=idx).groupby(ym).cumsum(); n=pd.Series(1,index=idx).groupby(ym).transform('sum'); w=(n-rk)<3
    for per,(a,b) in {'08-15':('2008','2015'),'16-26':('2016','2026')}.items():
        rr=r[a:b]; ww=w[a:b]; x=rr[ww]; y=rr[~ww]
        t=(x.mean()-y.mean())/np.sqrt(x.var()/len(x)+y.var()/len(y))
        m=(rr*ww).groupby(rr.index.year).sum()
        rows.append(dict(sym=s,per=per,win_bp=round(x.mean()*1e4,1),other_bp=round(y.mean()*1e4,1),diff_t=round(t,2),
                         win_vol_bp=round(x.std()*1e4,1),years_pos=f"{(m>0).sum()}/{len(m)}"))
R=pd.DataFrame(rows); print(R.to_string())
open('m3_bond_monthend_wide.md','w').write('# Month-end window (last 3 days) across bond ETFs (13 Dec 2026)\n\n'+R.to_markdown(index=False)+'\n')
