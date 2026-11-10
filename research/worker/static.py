# 10 Nov 2026: eval sizing under the STATIC $48,000 floor (Elite Access bought 2-16 Nov), integer MNQ contracts, v3s filters.
import sys; sys.path.insert(0,'/home/claude/trading-bot/research/worker'); sys.path.insert(0,'/home/claude/work')
import pandas as pd, numpy as np
from t2 import run, D
A,B,FA,FB=pd.read_pickle('/home/claude/work/chop.pkl')
def prep(a,b):
    a=a[a.vx<=2]; b=b[b.vx<=4]; return a, b
def sim(a,b,starts,risk=750,riskB=None,static=True,ndays=10,frac=None):
    riskB=riskB or risk; res=[]
    for s in starts:
        k=D.index(s); bal,hic,floor=50000,50000,48000; out='TIMEOUT'
        for d in D[k:k+ndays]:
            ra_=a.loc[d] if d in a.index else None; rb_=b.loc[d] if d in b.index else None
            def n_for(r,stop,room):
                if frac: r=frac*room
                n=min(30,int(r//(2*stop)))
                while n>0 and n*2*stop>room-150: n-=1
                return n
            pnl=0; room=bal-floor; used=0
            if ra_ is not None:
                na=n_for(risk,ra_.stop,room)
                if na>0:
                    pnl+=na*2*ra_.stop*ra_.R; used=na*2*ra_.stop
                    if ra_.xt<'11:00':
                        if ra_.R<0: rb_=None
                        room=bal+pnl-floor; used=0
            if rb_ is not None:
                nb=n_for(riskB,rb_.stop,room-used)
                if nb>0: pnl+=nb*2*rb_.stop*rb_.R
            bal+=pnl
            if bal<=floor: out='BREACH'; break
            if bal-50000>=3000: out='PASS'; break
            if not static: hic=max(hic,bal); floor=max(floor,min(hic-2000,50100))
        res.append(out)
    v=pd.Series(res).value_counts(normalize=True); return round(v.get('PASS',0)*100,1), round(v.get('BREACH',0)*100,1)
starts=D[60:-10]; e=[d for d in starts if d.year<=2020]; l=[d for d in starts if d.year>2020]
a,b=prep(A,B)
# random-direction versions with the same days/filters/stops
def randv(seed):
    Ar=run('10:30',0.004,0.25,2,mode='rand',seed=seed).set_index('d'); Br=run('11:00',0.0,0.25,3,mode='rand',seed=seed+50).set_index('d')
    return Ar[Ar.index.isin(a.index)], Br[Br.index.isin(b.index)]
R=[randv(s) for s in range(3)] if __name__=="__main__" else []
if __name__=="__main__": print('variant | pass/breach all | 15-20 | 21-25 | random-dir pass (3 seeds)')
V=[('trailing $750 (old rules)',dict(static=False)),('static $750',{}),('static $1000',dict(risk=1000)),('static $1250',dict(risk=1250)),
   ('static $1500',dict(risk=1500)),('static $2000',dict(risk=2000)),('static A $1000 B $750',dict(risk=1000,riskB=750)),
   ('static A $1250 B $750',dict(risk=1250,riskB=750)),('static room/3',dict(frac=1/3)),('static room/2',dict(frac=0.5)),
   ('static $750, 21 days',dict(ndays=21)),('static $1000, 21 days',dict(risk=1000,ndays=21))]
for nm,kw in (V if __name__=="__main__" else []):
    rr=[sim(ra,rb,starts,**kw)[0] for ra,rb in R]
    print('%-26s %s %s %s | rand %s'%(nm,sim(a,b,starts,**kw),sim(a,b,e,**kw),sim(a,b,l,**kw),rr))
