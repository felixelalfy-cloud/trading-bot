from t2 import *
A=run('10:30',0.004,0.25,2); B=run('11:00',0.0,0.25,3)
m=A.merge(B,on='d',suffixes=('A','B'))
opp=m[m.sideA!=m.sideB]; print('opposite days',len(opp),'R %.3f'%opp.RB.mean(), 'by half', opp.groupby(opp.d.map(lambda x:x.year<=2020)).RB.agg(['count','mean']).round(2).to_dict())
same=m[m.sideA==m.sideB]; print('same',len(same),'yrs+ %d/11'%(same.groupby('yA').RB.mean()>0).sum(), same.groupby('yA').RB.mean().round(2).tolist())
Bn=B[~B.d.isin(A.d)]; print('B no-A days',len(Bn),'%.3f'%Bn.R.mean(),'yrs+ %d/11'%(Bn.groupby('y').R.mean()>0).sum())
# realistic overlap sim
Ad=A.set_index('d'); Bd=B.set_index('d')
def simreal(starts,risk=750,bmode='all',riskB=None):
    riskB=riskB or risk; res=[]
    for s in starts:
        k=D.index(s); bal,hic,floor=50000,50000,48000; out='TIMEOUT'; worst=0
        for d in D[k:k+10]:
            a=Ad.loc[d] if d in Ad.index else None; b=Bd.loc[d] if d in Bd.index else None
            if b is not None and bmode=='same' and a is not None and a.side!=b.side: b=None
            if b is not None and bmode=='noopp' and a is not None and a.side!=b.side: b=None
            room=bal-floor-150; pnl=0
            if a is not None:
                ra=min(risk,room)
                if ra<50: a=None
            if a is not None:
                if a.xt<'11:00':   # closed before B
                    pnl+=a.R*ra; 
                    if a.R<0: b=None
                    if b is not None:
                        rb=min(riskB,bal+pnl-floor-150)
                        if rb>=50: pnl+=b.R*rb
                else:            # overlap: B sized on room left if A stops out
                    pnl+=a.R*ra
                    if b is not None:
                        rb=min(riskB,room-ra)
                        if rb>=50: pnl+=b.R*rb
            elif b is not None:
                rb=min(riskB,room)
                if rb>=50: pnl+=b.R*rb
            bal+=pnl
            if bal<=floor: out='BREACH'; break
            if bal-50000>=3000: out='PASS'; break
            hic=max(hic,bal); floor=max(floor,min(hic-2000,50100))
        res.append(out)
    s=pd.Series(res).value_counts(normalize=True); return round(s.get('PASS',0),3), round(s.get('BREACH',0),4)
starts=D[60:-10]; e=[d for d in starts if d.year<=2020]; l=[d for d in starts if d.year>2020]
for nm,kw in [('v2 real overlap',{}),('B $500',dict(riskB=500)),('B $375',dict(riskB=375)),('all $600',dict(risk=600)),('all $900',dict(risk=900)),('all $1000',dict(risk=1000))]:
    print(nm,'all',simreal(starts,**kw),'15-20',simreal(e,**kw),'21-25',simreal(l,**kw))
print('old sequential',sim(comb(A,B),starts))
