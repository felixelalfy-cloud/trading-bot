# 15 Nov: bold vs fixed under EOD TRAILING $2,000 (locks at +$100) instead of the static floor (3rd-party pages say Top One uses EOD trailing).
import numpy as np
src=open('research/worker/bold2.py').read().split('for at in')[0]; exec(src)
def sim_eod(P,D,starts,W,mode,risk,tm,seed,stopk,dirm):
    rs=np.random.default_rng(seed); coins={d:(1 if rs.random()<0.5 else -1) for d in D}; out=[]
    for s in starts:
        k=D.index(s); bal=0; hi=0; floor=-2000; res=0
        for d in D[k:k+W]:
            p=P[d]; stop=stopk*p[4]; room=bal-floor; need=3000-bal
            r=risk if mode=='fixed' else min(risk,room-150)
            n=min(30,int(r//(2*stop)))
            while n>0 and n*2*stop+n*2.4>room-150: n-=1
            if n==0: continue
            tgt=tm*stop if mode=='fixed' else (need+n*2.4)/(2*n)
            side=coins[d] if dirm=='coin' else p[5]
            bal+=trade(p,side,stop,tgt)*2*n-n*2.4
            if bal<=floor: res=-1; break
            if bal>=3000: res=1; break
            hi=max(hi,bal); floor=max(floor,min(hi-2000,100))
        out.append(res)
    return 100*np.mean(np.array(out)==1)
P=prep('10:30'); D=sorted(P); st=D[:-25:3]
for W in (10,21):
    for dirm,seeds in (('coin',range(3)),('mom',range(1))):
        print(W,dirm,'EOD fixed750/2R',round(np.mean([sim_eod(P,D,st,W,'fixed',750,2.0,s,0.25,dirm) for s in seeds]),1),
              'EOD bold1500',round(np.mean([sim_eod(P,D,st,W,'bold',1500,0,s,0.25,dirm) for s in seeds]),1))
