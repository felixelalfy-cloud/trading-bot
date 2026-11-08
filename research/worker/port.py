import pandas as pd, numpy as np
D=pd.read_parquet('/home/claude/data/daily.parquet'); D=D[D.index>=D.index[60]]
cost=1.5/D.c
def sig(at,th,vw=True):
    p=D['p'+at]; mv=p/D.o-1; v=D['vw'+at]
    return pd.Series(np.where((mv>=th)&(p>v),1,np.where((mv<=-th)&(p<v),-1,0)),index=D.index)
def timed(s,at): return (s*(D.p1559/D['p'+at]-1)-cost*(s!=0)).fillna(0)
# TREND-A with stop/target as in plan (approx with daily table: stop 0.25*atr10, 2R) -> need intraday path; use 5-min file
b=pd.read_parquet('/home/claude/data/nq5_rth.parquet'); b=b[b.index.strftime('%H:%M')<='15:55']
G={pd.Timestamp(d):g for d,g in b.groupby(b.index.date)}
def bracket(s,at,stopk,tR):
    out=pd.Series(0.0,index=D.index)
    for d in D.index[s!=0]:
        g=G.get(d); 
        if g is None: continue
        t=list(g.index.strftime('%H:%M')); k=at[:2]+':'+at[2:]
        if k not in t: continue
        i=t.index(k); e=g.open.iloc[i]; sd=s[d]; st_=stopk*D.atr10[d]; stp=e-sd*st_; tg=e+sd*tR*st_; ex=g.close.iloc[-1]
        for j in range(i,len(g)):
            bb=g.iloc[j]
            if (sd>0 and bb.low<=stp) or (sd<0 and bb.high>=stp): ex=stp; break
            if (sd>0 and bb.high>=tg) or (sd<0 and bb.low<=tg): ex=tg; break
        out[d]=sd*(ex/e-1)-cost[d]
    return out
S={}
S['TREND-A (bracket)']=bracket(sig('1030',0.004),'1030',0.25,2)
S['TREND-A (hold to close)']=timed(sig('1030',0.004),'1030')
S['PM13:30 0.5% (hold)']=timed(sig('1330',0.005),'1330')
S['PM13:30 bracket 0.15atr 3R']=bracket(sig('1330',0.005),'1330',0.15,3)
S['BH NQ']=(D.c/D.pc-1).fillna(0)
S['A+PM']=S['TREND-A (hold to close)']+S['PM13:30 0.5% (hold)']
S['BH + A+PM overlay']=S['BH NQ']+S['A+PM']
def m(r):
    eq=(1+r).cumprod(); dd=(eq/eq.cummax()-1).min(); yr=r.groupby(r.index.year).sum()
    return dict(ann=round(100*r.mean()*252,1),vol=round(100*r.std()*np.sqrt(252),1),sharpe=round(r.mean()/r.std()*np.sqrt(252),2),maxDD=round(100*dd,1),yrs_pos=f'{(yr>0).sum()}/{len(yr)}',
       h1=round(100*r[r.index.year<=2020].mean()*252,1),h2=round(100*r[r.index.year>2020].mean()*252,1),corrBH=round(np.corrcoef(r,S['BH NQ'])[0,1],2))
print(pd.DataFrame({k:m(v) for k,v in S.items()}).T.to_string())
pd.DataFrame(S).to_pickle('/home/claude/work/port.pkl')
