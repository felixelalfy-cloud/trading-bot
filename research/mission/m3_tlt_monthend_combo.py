"""13 Dec 2026 (worker): month-end Treasury sleeve next to the paper core (MRD + 0.5 ROT TLT/IAU 126d).
Sleeve: hold TLT or IEF the last 3 trading days of each month, weight w (0.25/0.5). Cost 0.03%/side.
Rule fixed in advance (same as other variant tests): add only if Sharpe +0.05 in BOTH 2006-15 and 2016-26."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats, alpha
px = yf.download(['QQQ','SMH','XLK','TLT','IEF','IAU'], start='2003-01-01', auto_adjust=True, progress=False)
C,H,L=px['Close'],px['High'],px['Low']; R=C.pct_change(); COST=0.0003; idx=C.index
legs=[]
for s in ['QQQ','SMH','XLK']:
    c=C[s]; ibs=(c-L[s])/(H[s]-L[s]).replace(0,np.nan)
    pos=((ibs<0.3)|((rsi2(c)<20)&(c>c.rolling(200).mean()))).astype(float).shift(1).fillna(0)
    legs.append(pos*R[s]-pos.diff().abs().fillna(0)*COST)
mrd=pd.concat(legs,axis=1).mean(axis=1)
ym=idx.to_period('M'); last=pd.Series(idx,index=idx).groupby(ym).transform('max')==idx
mom=C[['TLT','IAU']]/C[['TLT','IAU']].shift(126)-1
tgt=pd.DataFrame(np.nan,index=idx,columns=['TLT','IAU'])
for d in idx[last]:
    m=mom.loc[d].dropna(); m=m[m>0]; row={'TLT':0.0,'IAU':0.0}
    if len(m): row[m.idxmax()]=1.0
    tgt.loc[d]=pd.Series(row)
W=tgt.ffill().fillna(0).shift(1).fillna(0)
rot=(W*R[['TLT','IAU']]).sum(axis=1)-W.diff().abs().sum(axis=1).fillna(0)*COST
core=mrd+0.5*rot
rank=pd.Series(1,index=idx).groupby(ym).cumsum(); n=pd.Series(1,index=idx).groupby(ym).transform('sum')
win=((n-rank)<3).astype(float)
rows=[]
for sym in ['TLT','IEF']:
    sl=win*R[sym]-win.diff().abs().fillna(0)*COST
    for w in (0.25,0.5):
        for per,a,b in [('2006-15','2006','2015'),('2016-26','2016','2026')]:
            x=(core+w*sl).loc[a:b]; rows.append(dict(sleeve=sym,w=w,period=per,**stats(x)))
for per,a,b in [('2006-15','2006','2015'),('2016-26','2016','2026')]:
    rows.append(dict(sleeve='core only',w=0,period=per,**stats(core.loc[a:b])))
    print(per,'corr core vs TLT-sleeve',round(core.loc[a:b].corr((win*R['TLT']).loc[a:b]),2))
D=pd.DataFrame(rows); print(D.to_string())
open('m3_tlt_monthend_combo.md','w').write('# Month-end Treasury sleeve next to MRD + 0.5 ROT (13 Dec 2026)\n\n'+D.to_markdown(index=False)+'\n')
