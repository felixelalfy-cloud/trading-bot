"""13 Dec 2026 (worker): MAX effect (Bali-Cakici-Whitelaw 2011) in the 346 large caps. Fixed in advance: at each month end rank by
the highest daily return of the month; long the lowest-MAX quintile, short the highest, equal weight, next month. Cost 0.05%/side
on full turnover. Spread Sharpe per period 2004-12 / 2013-19 / 2020-26 and long-only low-MAX vs equal weight."""
import pandas as pd, numpy as np
from lib import stats
C=pd.read_pickle('/tmp/claude-0/pead_oc.pkl')['Close'].drop(columns='SPY'); R=C.pct_change()
ym=R.index.to_period('M'); mx=R.groupby(ym).max(); mret=(1+R).groupby(ym).prod()-1
rows=[]; ls=[]; lo=[]
for k in range(1,len(mx)-1):
    m=mx.iloc[k-1].dropna(); r=mret.iloc[k]
    m=m[r.reindex(m.index).notna()]
    if len(m)<100: continue
    q=pd.qcut(m.rank(method='first'),5,labels=False)
    low=r[q[q==0].index].mean(); high=r[q[q==4].index].mean(); ew=r[m.index].mean()
    ls.append((mx.index[k],low-high-0.002)); lo.append((mx.index[k],low-ew))
LS=pd.Series(dict(ls)); LO=pd.Series(dict(lo))
for per,a,b in [('04-12',2004,2012),('13-19',2013,2019),('20-26',2020,2026)]:
    x=LS[(LS.index.year>=a)&(LS.index.year<=b)]; y=LO[(LO.index.year>=a)&(LO.index.year<=b)]
    rows.append(dict(per=per,months=len(x),ls_mean_pct=round(x.mean()*100,2),ls_sharpe=round(x.mean()/x.std()*np.sqrt(12),2),ls_t=round(x.mean()/x.std()*np.sqrt(len(x)),2),
                     lowmax_vs_ew_pct=round(y.mean()*100,2),lowmax_t=round(y.mean()/y.std()*np.sqrt(len(y)),2)))
D=pd.DataFrame(rows); print(D.to_string())
open('m3_max_effect.md','w').write('# MAX effect in 346 large caps (13 Dec 2026)\n\n'+D.to_markdown(index=False)+'\n')
