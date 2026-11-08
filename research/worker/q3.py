from t2 import *
import itertools
A0=run('10:30',0.004,0.25,2); B0=run('11:00',0.0,0.25,3)
def simreal(A,B,starts,risk=750,riskB=None,bopen='add',bnoA=True,riskBopen=None):
    Ad=A.set_index('d'); Bd=B.set_index('d'); riskB=riskB or risk; riskBopen=riskBopen if riskBopen is not None else riskB; res=[]
    for s in starts:
        k=D.index(s); bal,hic,floor=50000,50000,48000; out='TIMEOUT'
        for d in D[k:k+10]:
            a=Ad.loc[d] if d in Ad.index else None; b=Bd.loc[d] if d in Bd.index else None
            if a is None and not bnoA: b=None
            room=bal-floor-150; pnl=0; ra=0
            if a is not None:
                ra=min(risk,room)
                if ra<50: a=None
            if a is not None:
                if a.xt<'11:00':
                    pnl+=a.R*ra
                    if a.R<0: b=None
                    if b is not None:
                        rb=min(riskB,bal+pnl-floor-150)
                        if rb>=50: pnl+=b.R*rb
                else:
                    pnl+=a.R*ra
                    if b is not None and bopen!='skip':
                        rb=min(riskBopen,room-ra)
                        if rb>=50: pnl+=b.R*rb
            elif b is not None:
                rb=min(riskB,room)
                if rb>=50: pnl+=b.R*rb
            bal+=pnl
            if bal<=floor: out='BREACH'; break
            if bal-50000>=3000: out='PASS'; break
            hic=max(hic,bal); floor=max(floor,min(hic-2000,50100))
        res.append(out)
    s=pd.Series(res).value_counts(normalize=True); return round(s.get('PASS',0),3), round(s.get('BREACH',0),3)
starts=D[60:-10]; e=[d for d in starts if d.year<=2020]; l=[d for d in starts if d.year>2020]
V={'v2 real':{}, 'skip B if A open':dict(bopen='skip'), 'B only on A days':dict(bnoA=False), 'skip B if A open + no B w/o A':dict(bopen='skip',bnoA=False),
   'B half if A open':dict(riskBopen=375),'A only':dict(bopen='skip',bnoA=False,riskB=1), 'A $1000 + B $750':dict(risk=1000,riskB=750),
   'A $1200, B only if A closed':dict(risk=1200,riskB=750,bopen='skip'), 'A $1500 only':dict(risk=1500,bopen='skip',bnoA=False,riskB=1)}
for nm,kw in V.items():
    print('%-32s all %s 15-20 %s 21-25 %s'%(nm,simreal(A0,B0,starts,**kw),simreal(A0,B0,e,**kw),simreal(A0,B0,l,**kw)))
print('RANDOM direction baselines (same times/stops):')
for sd in range(4):
    Ar=run('10:30',0.004,0.25,2,mode='rand',seed=sd); Br=run('11:00',0.0,0.25,3,mode='rand',seed=sd+50)
    print(sd,'v2-real-rand',simreal(Ar,Br,starts),'skipBopen-rand',simreal(Ar,Br,starts,bopen='skip'),'A1200-rand',simreal(Ar,Br,starts,risk=1200,riskB=750,bopen='skip'))
