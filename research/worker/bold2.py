# 15 Nov: neighbours for bold.py (entry 10:00/11:00, stop 0.15/0.35 ATR) + direction = 9:30->entry momentum (crude TREND proxy).
import pandas as pd, numpy as np
b=pd.read_parquet('/home/claude/data/nq5_rth.parquet'); b['d']=b.index.date; g=b.groupby('d')
rng=(g.high.max()-g.low.min()); cnt=g.size(); atr=rng.rolling(10).mean().shift(1)
def prep(at):
    P={}
    for d in cnt.index:
        if cnt[d]<70 or np.isnan(atr[d]): continue
        x=g.get_group(d); t=list(x.index.strftime('%H:%M'))
        if at not in t: continue
        i=t.index(at); P[d]=(x.open.values[i],x.high.values[i:],x.low.values[i:],x.close.values[-1],atr[d],np.sign(x.open.values[i]-x.open.values[0]) or 1)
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
def sim(P,D,starts,W,mode,risk,tm,seed,stopk,dirm):
    rs=np.random.default_rng(seed); coins={d:(1 if rs.random()<0.5 else -1) for d in D}; out=[]
    for s in starts:
        k=D.index(s); bal=0; res=0
        for d in D[k:k+W]:
            p=P[d]; stop=stopk*p[4]; room=bal+2000; need=3000-bal
            r=risk if mode=='fixed' else min(risk,room-150)
            n=min(30,int(r//(2*stop)))
            while n>0 and n*2*stop+n*2.4>room-150: n-=1
            if n==0: continue
            tgt=tm*stop if mode=='fixed' else (need+n*2.4)/(2*n)
            side=coins[d] if dirm=='coin' else p[5]
            bal+=trade(p,side,stop,tgt)*2*n-n*2.4
            if bal<=-2000: res=-1; break
            if bal>=3000: res=1; break
        out.append(res)
    return 100*np.mean(np.array(out)==1)
for at in ('10:00','10:30','11:00'):
    P=prep(at); D=sorted(P); st=D[:-25:3]; h1=[s for s in st if s.year<=2020]; h2=[s for s in st if s.year>=2021]
    for sk in (0.15,0.25,0.35):
        for dirm in ('coin','mom'):
            seeds=range(3) if dirm=='coin' else range(1)
            r=[]
            for W in (10,21):
                for mode,risk,tm in (('fixed',750,2.0),('bold',1500,0)):
                    r.append(round(np.mean([sim(P,D,st,W,mode,risk,tm,s,sk,dirm) for s in seeds]),1))
            hb=[round(np.mean([sim(P,D,h,10,'bold',1500,0,s,sk,dirm) for s in seeds]),1) for h in (h1,h2)]
            print(at,sk,dirm,'10d fixed/bold',r[0],r[1],'21d fixed/bold',r[2],r[3],'bold10d halves',hb,flush=True)
