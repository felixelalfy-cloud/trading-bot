# 11 Nov 2026: CONDITIONAL eval odds. Felix is ~-$662 after Day 1 (static floor $48,000 -> room ~$1,338).
# Question: from here, which size gives the best pass odds over the remaining window (~20 trading days to ~9 Dec; also 9 days to 20 Nov)?
import sys; sys.path.insert(0,'/home/claude/trading-bot/research/worker')
import pandas as pd, numpy as np
from t2 import run, D
A,B,FA,FB=pd.read_pickle('/home/claude/work/chop.pkl')
a=A[A.vx<=2]; b=B[B.vx<=4]
def sim(a,b,starts,start_pnl=-662,risk=750,ndays=20,fixed=None,minn=0,static=True):
    res=[]
    for s in starts:
        k=D.index(s); bal=50000+start_pnl; floor=48000; out='TIMEOUT'
        for d in D[k:k+ndays]:
            ra_=a.loc[d] if d in a.index else None; rb_=b.loc[d] if d in b.index else None
            def n_for(r,stop,room):
                n=fixed if fixed else min(30,int(r//(2*stop)))
                n=max(n,minn)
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
                nb=n_for(risk,rb_.stop,room-used)
                if nb>0: pnl+=nb*2*rb_.stop*rb_.R
            bal+=pnl
            if bal<=floor: out='BREACH'; break
            if bal-50000>=3000: out='PASS'; break
        res.append(out)
    v=pd.Series(res).value_counts(normalize=True)
    return round(v.get('PASS',0)*100,1), round(v.get('BREACH',0)*100,1)
starts=D[60:-21]; e=[d for d in starts if d.year<=2020]; l=[d for d in starts if d.year>2020]
def randv(seed):
    # one coin per day for both setups
    Ar=run('10:30',0.004,0.25,2,mode='rand',seed=seed).set_index('d'); Br=run('11:00',0.0,0.25,3,mode='rand',seed=seed).set_index('d')
    return Ar[Ar.index.isin(a.index)], Br[Br.index.isin(b.index)]
R=[randv(s) for s in range(3)]
V=[('$750 (now 2 MNQ)',{}),('$500',dict(risk=500)),('1 MNQ fixed',dict(fixed=1)),('$1000',dict(risk=1000)),('$1250',dict(risk=1250)),
   ]
for nd in ([int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else (9,20)):
  for sp in ([int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else (-662,0)):
    print(f'\n== start P&L {sp}, {nd} trading days left | pass/breach all | 15-20 | 21-25 | random-dir pass x3')
    for nm,kw in V:
        rr=[sim(ra,rb,starts,start_pnl=sp,ndays=nd,**kw)[0] for ra,rb in R]
        print('%-18s %s %s %s | rand %s'%(nm,sim(a,b,starts,start_pnl=sp,ndays=nd,**kw),sim(a,b,e,start_pnl=sp,ndays=nd,**kw),sim(a,b,l,start_pnl=sp,ndays=nd,**kw),rr))
