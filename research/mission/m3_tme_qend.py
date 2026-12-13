"""tme: is the bond month-end rally bigger at QUARTER-ends (Mar/Jun/Sep/Dec: balance-sheet window dressing, bigger index flows)?
Hypothesis fixed before looking. DGS10/DGS30 last-3-day yield change (bp), 1986-2005 / 2006-26."""
import pandas as pd, numpy as np
L=['# tme by month type: quarter-end months (Mar/Jun/Sep/Dec) vs others','','| series | period | quarter-end bp (n) | other bp (n) | diff | t |','|---|---|---|---|---|---|']
for f in ['DGS10','DGS30']:
    y=pd.read_csv(f'research/mission/fred_{f}.csv',index_col=0,parse_dates=True).iloc[:,0].apply(pd.to_numeric,errors='coerce').dropna()*100
    d=y.diff().dropna(); pos=d.groupby(d.index.to_period('M')).cumcount(ascending=False)
    w=d[pos<3]; wm=w.groupby(w.index.to_period('M')).sum()
    for a,b in [('1986','2005'),('2006','2026')]:
        x=wm.loc[a:b]; rf=x[x.index.month.isin([3,6,9,12])]; ot=x[~x.index.month.isin([3,6,9,12])]
        if len(rf)<10: continue
        t=(rf.mean()-ot.mean())/np.sqrt(rf.var()/len(rf)+ot.var()/len(ot))
        L.append(f'| {f} | {a}-{b} | {rf.mean():+.2f} ({len(rf)}) | {ot.mean():+.2f} ({len(ot)}) | {rf.mean()-ot.mean():+.2f} | {t:.2f} |')
open('research/mission/m3_tme_qend.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
