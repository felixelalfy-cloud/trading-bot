# 12 Nov 2026: same v3s plan ($750, room-150 guard, whole MNQ) under different prop-firm RULE TYPES.
# Question (Felix, 11 Nov): which firm/rule set gives the best pass odds before he buys? Rule types, not brands (brands change rules often).
import sys; sys.path.insert(0,'/home/claude/trading-bot/research/worker'); sys.path.insert(0,'/home/claude/work')
import pandas as pd, numpy as np
from t2 import run, D
from trend import days
A,B,FA,FB=pd.read_pickle('/home/claude/work/chop.pkl')
a0=A[A.vx<=2].copy(); b0=B[B.vx<=4].copy()
def add_mae_mfe(df,at):
    # worst / best price move (in R, before costs) during the trade, needed for INTRADAY trailing drawdown
    mfe=[]
    for d,r in df.iterrows():
        g=days[d]; t=list(g.index.strftime('%H:%M')); i=t.index(at); j=t.index(r.xt)+1
        e=g.open.iloc[i]; s=r.stop; side=r.side
        h=g.high.values[i:j].max(); l=g.low.values[i:j].min()
        mfe.append(((h-e) if side>0 else (e-l))/s)
    df['mfe']=np.minimum(np.array(mfe), np.where(df.R>0, df.R+1.5/df.stop, 99))  # winners can't show more than target
    return df
a0=add_mae_mfe(a0,'10:30'); b0=add_mae_mfe(b0,'11:00')
def sim(a,b,starts,risk=750,ndays=21,dd=2000,mode='static',lock=50100,consist=None,dll=None,target=3000):
    res=[]; days_used=[]
    for s in starts:
        k=D.index(s); bal=50000; hi=50000; floor=50000-dd; out='TIMEOUT'; best=0; prof_days=[]
        for n_d,d in enumerate(D[k:k+ndays]):
            ra_=a.loc[d] if d in a.index else None; rb_=b.loc[d] if d in b.index else None
            def n_for(r,stop,room):
                n=min(30,int(r//(2*stop)))
                while n>0 and n*2*stop>room-150: n-=1
                return n
            room=bal-floor
            if dll: room=min(room,dll)
            pnl=0; used=0; peak_intraday=bal
            if ra_ is not None:
                na=n_for(risk,ra_.stop,room)
                if na>0:
                    peak_intraday=max(peak_intraday,bal+na*2*ra_.stop*ra_.mfe)
                    pnl+=na*2*ra_.stop*ra_.R; used=na*2*ra_.stop
                    if ra_.xt<'11:00':
                        if ra_.R<0: rb_=None
                        room=bal+pnl-floor; used=0
                        if dll: room=min(room,dll+min(pnl,0))
            if rb_ is not None:
                nb=n_for(risk,rb_.stop,room-used)
                if nb>0:
                    peak_intraday=max(peak_intraday,bal+pnl+nb*2*rb_.stop*rb_.mfe)
                    pnl+=nb*2*rb_.stop*rb_.R
            if mode=='intraday':   # floor follows the highest UNREALIZED equity during the day
                f2=min(peak_intraday-dd,lock)
                # breach if equity after the peak falls below the new floor (approx: end-of-day balance vs floor at peak)
                if bal+pnl<=max(floor,f2): out='BREACH'; break
                floor=max(floor,f2)
            bal+=pnl
            if bal<=floor: out='BREACH'; break
            if pnl>0: best=max(best,pnl)
            prof=bal-50000
            ok=prof>=target and (consist is None or best<=consist*prof)
            if ok: out='PASS'; days_used.append(n_d+1); break
            if mode=='eod': hi=max(hi,bal); floor=max(floor,min(hi-dd,lock))
        res.append(out)
    v=pd.Series(res).value_counts(normalize=True)
    return round(v.get('PASS',0)*100,1), round(v.get('BREACH',0)*100,1), (round(np.median(days_used),0) if days_used else None)
starts=D[60:-21]; e=[d for d in starts if d.year<=2020]; l=[d for d in starts if d.year>2020]
def randv(seed):
    Ar=run('10:30',0.004,0.25,2,mode='rand',seed=seed).set_index('d'); Br=run('11:00',0.0,0.25,3,mode='rand',seed=seed).set_index('d')
    Ar=Ar[Ar.index.isin(a0.index)].join(a0[['vx']]); Br=Br[Br.index.isin(b0.index)].join(b0[['vx']])
    return add_mae_mfe(Ar,'10:30'), add_mae_mfe(Br,'11:00')
R=[randv(s) for s in range(3)]
V=[('STATIC $2k floor (Top One deal)',dict(mode='static')),
   ('EOD trailing $2k, lock 50,100',dict(mode='eod')),
   ('EOD trailing $2k + 50% consistency',dict(mode='eod',consist=0.5)),
   ('EOD trailing $2k + 40% consistency',dict(mode='eod',consist=0.4)),
   ('EOD trailing $2k + DLL $1,000',dict(mode='eod',dll=1000)),
   ('INTRADAY trailing $2.5k (Apex-type)',dict(mode='intraday',dd=2500)),
   ('INTRADAY trailing $2k',dict(mode='intraday',dd=2000)),
   ('STATIC $2k, 10 days only',dict(mode='static',ndays=10)),
   ('EOD trailing $2k, 10 days only',dict(mode='eod',ndays=10)),
   ('EOD $2k, no time limit (60 days)',dict(mode='eod',ndays=60)),
]
print('rule set | pass% breach% median-days (all) | 15-20 | 21-25 | coin-flip pass x3')
for nm,kw in V:
    st=starts if kw.get('ndays',21)<=21 else D[60:-60]
    rr=[sim(ra,rb,st,**kw)[0] for ra,rb in R]
    ee=[x for x in st if x.year<=2020]; ll=[x for x in st if x.year>2020]
    print('%-38s %s %s %s | rand %s'%(nm,sim(a0,b0,st,**kw),sim(a0,b0,ee,**kw)[:2],sim(a0,b0,ll,**kw)[:2],rr))
