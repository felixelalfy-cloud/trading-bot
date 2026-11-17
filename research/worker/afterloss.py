# 17 Nov: state table for the bold play. From balance B with W days left: P(pass) if you continue (bold / fixed $750 2R / 1 MNQ), vs reset.
# Same sim as bold2.py: NQ 5m 2015-Jul 2025, entry 09:45 NY, stop 0.25 x ATR10, $2.40/MNQ, guard n*risk <= room-150, static floor -$2,000, coin direction (3 seeds).
import pandas as pd, numpy as np, sys
sys.path.insert(0,'/home/claude/trading-bot/research/worker')
b=pd.read_parquet('/home/claude/data/nq5_rth.parquet'); b['d']=b.index.date; g=b.groupby('d')
rng=(g.high.max()-g.low.min()); cnt=g.size(); atr=rng.rolling(10).mean().shift(1)
def prep(at):
    P={}
    for d in cnt.index:
        if cnt[d]<70 or np.isnan(atr[d]): continue
        x=g.get_group(d); t=list(x.index.strftime('%H:%M'))
        if at not in t: continue
        i=t.index(at); P[d]=(x.open.values[i],x.high.values[i:],x.low.values[i:],x.close.values[-1],atr[d])
    return P
def trade(p,side,stop,tgt):
    e,h,l,c=p[:4]
    for hh,ll in zip(h,l):
        if side>0:
            if ll<=e-stop: return -stop
            if hh>=e+tgt: return tgt
        else:
            if hh>=e+stop: return -stop
            if ll<=e-tgt: return tgt
    return (c-e)*side
def sim(P,D,starts,W,mode,B0,seed,sk=0.25):
    rs=np.random.default_rng(seed); coins={d:(1 if rs.random()<0.5 else -1) for d in D}; out=[]
    for s in starts:
        k=D.index(s); bal=B0; res=0
        for d in D[k:k+W]:
            p=P[d]; stop=sk*p[4]; room=bal+2000; need=3000-bal
            if mode=='fixed': r=750
            elif mode=='bold': r=min(1500,room-150)
            elif mode=='allin': r=room-150
            elif mode=='one': r=2*stop+3
            n=min(30,int(r//(2*stop)))
            while n>0 and n*2*stop+n*2.4>room-150: n-=1
            if n==0: continue
            tgt=2*stop if mode in('fixed',) else (need+n*2.4)/(2*n)
            bal+=trade(p,coins[d],stop,tgt)*2*n-n*2.4
            if bal<=-2000: res=-1; break
            if bal>=3000: res=1; break
        out.append(res)
    o=np.array(out); return 100*np.mean(o==1), 100*np.mean(o==0)
P=prep('09:45'); D=sorted(P); st=D[:-25:3]; h1=[s for s in st if s.year<=2020]; h2=[s for s in st if s.year>=2021]
for W in (9,20):
  for B0 in (0,-350,-700,-1000,-1354):
    row=[]
    for mode in ('bold','allin','fixed','one'):
        v=[sim(P,D,st,W,mode,B0,s) for s in range(3)]
        row.append(f"{mode} {np.mean([a for a,_ in v]):.1f}%")
    print(f"W={W} B0={B0}: "+' | '.join(row),flush=True)
# halves for the key cell
for nm,h in (('15-20',h1),('21-25',h2)):
    print(nm,'B0=-1354 W=20 allin',np.mean([sim(P,D,h,20,'allin',-1354,s)[0] for s in range(3)]).round(1),'| fresh bold W=21',np.mean([sim(P,D,h,21,'bold',0,s)[0] for s in range(3)]).round(1))
