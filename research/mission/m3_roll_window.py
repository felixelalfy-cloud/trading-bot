"""13 Dec 2026 (worker): commodity-index roll window (GSCI 'Goldman roll' = business days 5-9 of the month). Fixed in advance:
does USO/UNG/DBC/DBO underperform on return days 5..9 of each month (rolling funds get hit by front-runners)?
Strategy = short the ETF on those days (cost 0.03%/side + borrow ignored). Periods 2008-15 / 2016-26."""
import yfinance as yf, pandas as pd, numpy as np
from lib import stats
S=['USO','UNG','DBC','DBO','GSG']
px=yf.download(S,start='2007-06-01',auto_adjust=True,progress=False)['Close']
rows=[]
for s in S:
    r=px[s].pct_change().dropna(); idx=r.index; ym=idx.to_period('M')
    rk=pd.Series(1,index=idx).groupby(ym).cumsum(); w=(rk>=5)&(rk<=9)
    sh=-(r*w)-0.0003*(w.astype(int).diff().abs().fillna(0))
    for per,(a,b) in {'08-15':('2008','2015'),'16-26':('2016','2026')}.items():
        rr=r[a:b]; ww=w[a:b]; x=rr[ww]; y=rr[~ww]
        t=(x.mean()-y.mean())/np.sqrt(x.var()/len(x)+y.var()/len(y))
        st=stats(sh[a:b])
        rows.append(dict(sym=s,per=per,win_bp=round(x.mean()*1e4,1),other_bp=round(y.mean()*1e4,1),diff_t=round(t,2),short_sharpe=st['sharpe'],short_cagr=st['cagr'],short_dd=st['maxdd']))
R=pd.DataFrame(rows); print(R.to_string())
open('m3_roll_window.md','w').write('# Commodity roll window (business days 5-9) short test (13 Dec 2026)\n\n'+R.to_markdown(index=False)+'\n')
