"""Deeper check of the live 'tme' sleeve (long Treasuries in the last trading days of the month) on 1962-1985,
older than every period used so far (1986-2026). FRED DGS10/DGS20 daily yields: mean yield change (bp) on the
last 3 and last 4 trading days of each month vs all other days. Negative = bonds rally into month-end."""
import pandas as pd, numpy as np
out=['# Treasury month-end on 1962-1985 (yields, bp per day)','','| series | period | window | window bp/day | other bp/day | diff | t | n months |','|---|---|---|---|---|---|---|---|']
for f in ['DGS10','DGS20']:
    y=pd.read_csv(f'research/mission/fred_{f}.csv',index_col=0,parse_dates=True).iloc[:,0].apply(pd.to_numeric,errors='coerce').dropna()*100
    d=y.diff().dropna(); pos=d.groupby(d.index.to_period('M')).cumcount(ascending=False)  # 0 = last day of month
    for a,b in [('1962','1973'),('1974','1985'),('1962','1985'),('1986','2005'),('2006','2026')]:
        for k in (3,4):
            x=d.loc[a:b]; p=pos.loc[a:b]
            if len(x)<100: continue
            w=x[p<k]; o=x[p>=k]
            wm=w.groupby(w.index.to_period('M')).sum(); om=o.groupby(o.index.to_period('M')).mean()*k
            diff=(wm-om).dropna(); t=diff.mean()/diff.std()*np.sqrt(len(diff))
            out.append(f'| {f} | {a}-{b} | last {k} | {w.mean():+.2f} | {o.mean():+.2f} | {w.mean()-o.mean():+.2f} | {t:.2f} | {len(diff)} |')
open('research/mission/m3_tme_1962.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
