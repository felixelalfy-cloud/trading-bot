import pandas as pd, numpy as np
x=pd.read_parquet('/home/claude/data/nq1_all.parquet')[['open','high','low','close']]
x=x[x.index>='2015-03-01']
hm=x.index.strftime('%H:%M'); dt=x.index.date
def window(e,ex,name,cost=2.0):
    # entry at minute e on calendar day D (evening, D Sun-Thu) -> exit at minute ex on next calendar day; if e<'12:00' same day
    E=x[hm==e]; X=x[hm==ex]
    eo=pd.Series(E.open.values,index=pd.to_datetime(E.index.date)); xo=pd.Series(X.open.values,index=pd.to_datetime(X.index.date))
    rows=[]
    for d,pe in eo.items():
        d2=d+pd.Timedelta(days=1) if e>'12:00' else d
        if d2 not in xo.index: continue
        seg=x[(x.index>=pd.Timestamp(d.date()).tz_localize('America/New_York')+pd.Timedelta(hours=int(e[:2]),minutes=int(e[3:])))&(x.index<pd.Timestamp(d2.date()).tz_localize('America/New_York')+pd.Timedelta(hours=int(ex[:2]),minutes=int(ex[3:])))]
        if len(seg)<30: continue
        rows.append((d2,(xo[d2]-pe-cost)/pe,(seg.low.min()-pe)/pe))
    r=pd.DataFrame(rows,columns=['d','ret','mae']).set_index('d').ret
    y=r.groupby(r.index.year).mean()
    print(f'{name:34s} n={len(r)} mean {1e4*r.mean():5.2f}bp t={r.mean()/r.std()*np.sqrt(len(r)):5.2f} win {100*(r>0).mean():.0f}% yrs+ {(y>0).sum()}/{len(y)} 15-20 {1e4*r[r.index.year<=2020].mean():5.2f} 21-25 {1e4*r[r.index.year>2020].mean():5.2f}')
    return r
R={}
R['A']=window('18:01','09:29','long 18:01 -> 09:29 ET')
R['B']=window('18:01','02:59','long 18:01 -> 02:59 ET (Asia)')
R['C']=window('03:00','09:29','long 03:00 -> 09:29 ET (Europe)')
R['D']=window('20:00','09:29','long 20:00 -> 09:29 ET')
R['E']=window('09:30','15:59','long 09:30 -> 15:59 ET (RTH ref)')
pd.DataFrame(R).to_pickle('/home/claude/work/on.pkl')
