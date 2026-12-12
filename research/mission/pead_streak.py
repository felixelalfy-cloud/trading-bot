"""13 Dec 2026 (worker): PEAD filter 'beat streak' fixed in advance.
S1: the previous report of the same stock was also a beat (surprise > 0).
S2: the previous report was also a PEAD trigger (gap >= 5, held, beat).
Within live triggers (gap>=5 & held & beat), compare x40 (40d excess vs SPY) in vs out per period, both universes.
Pass = in > out in all 3 periods on BOTH sets and pooled diff t >= 2 (quarter-clustered)."""
import numpy as np, pandas as pd
rows=[]
for name,f in [('live107','pead_events.csv'),('unseen239','pead_events_wide.csv')]:
    E=pd.read_csv(f,parse_dates=['day']).sort_values(['sym','day'])
    E['trig']=(E.gap>=5)&E.held&(E.surprise>0)
    E['prev_beat']=E.groupby('sym').surprise.shift(1)>0
    E['prev_trig']=E.groupby('sym').trig.shift(1).fillna(False).astype(bool)
    T=E[E.trig & E.x40.notna()].copy()
    T['per']=pd.cut(T.day.dt.year,[2000,2012,2019,2030],labels=['04-12','13-19','20-26'])
    T['q']=T.day.dt.to_period('Q')
    for flt in ['prev_beat','prev_trig']:
        for per,g in list(T.groupby('per',observed=True))+[('all',T)]:
            a=g[g[flt]].x40; b=g[~g[flt]].x40
            if per=='all':
                # quarter-clustered diff t: per-quarter mean diff
                qd=g.groupby('q').apply(lambda h: h[h[flt]].x40.mean()-h[~h[flt]].x40.mean()).dropna()
                t=qd.mean()/qd.std()*len(qd)**.5
            else:
                t=(a.mean()-b.mean())/np.sqrt(a.var()/len(a)+b.var()/len(b))
            rows.append(dict(set=name,filter=flt,per=per,n_in=len(a),in_mean=round(a.mean(),2),n_out=len(b),out_mean=round(b.mean(),2),diff_t=round(t,2)))
R=pd.DataFrame(rows); print(R.to_string())
open('pead_streak.md','w').write('# PEAD beat-streak filter (fixed in advance; 13 Dec 2026, worker)\n\nx40 = 40d excess vs SPY (%). all-row t = quarter-clustered.\n\n'+R.to_markdown(index=False)+'\n')
