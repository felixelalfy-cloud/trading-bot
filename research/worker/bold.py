# 15 Nov 2026 night run: "bold play" vs "timid play" for the Top One static-floor eval WHEN THERE IS NO EDGE.
# Why: 14 Nov out-of-sample check found TREND-A ~0R in 2026 -> treat direction as a coin flip.
# With zero edge, gambler's-ruin math says P(+3000 before -2000) <= 2000/5000 = 40%, and you get closest to it with
# FEW, LARGE bets (costs and timeouts eat many small bets). This measures it on real NQ 5-min paths (2015-Jul 2025).
# Entry 10:30 NY bar open (16:30 Berlin), coin-flip direction (one coin per day), stop = 0.25*ATR10 (same as TREND-A),
# exit at stop / target / 15:55 close. Cost $2.40 per MNQ round trip. Static floor -$2,000, pass +$3,000.
# Size guard as in the real plan: n*stop*$2 + costs <= room - $150. Max 30 MNQ. Stop-first if a bar hits both.
import pandas as pd, numpy as np, sys
b=pd.read_parquet('/home/claude/data/nq5_rth.parquet')
b['d']=b.index.date
g=b.groupby('d')
rng=(g.high.max()-g.low.min()); cnt=g.size()
atr=rng.rolling(10).mean().shift(1)
days=[d for d in cnt.index if cnt[d]>=70 and not np.isnan(atr[d])]
P={}
for d in days:
    x=g.get_group(d); t=x.index.strftime('%H:%M')
    if '10:30' not in t: continue
    i=list(t).index('10:30')
    P[d]=(x.open.values[i], x.high.values[i:], x.low.values[i:], x.close.values[-1], atr[d])
D=sorted(P)
def trade(d, side, stop, tgt):
    e,h,l,c,_=P[d]
    for hh,ll in zip(h,l):
        if side>0:
            if ll<=e-stop: return -stop
            if hh>=e+tgt: return tgt
        else:
            if hh>=e+stop: return -stop
            if ll<=e-tgt: return tgt
    return (c-e)*side
def sim(starts, W, mode, risk=750, tm=2.0, seed=0, stopk=0.25):
    rs=np.random.default_rng(seed); out=[]
    coins={d:(1 if rs.random()<0.5 else -1) for d in D}
    for s in starts:
        k=D.index(s); bal=0.0; res='TIMEOUT'
        for d in D[k:k+W]:
            stop=stopk*P[d][4]; room=bal+2000; need=3000-bal
            r=risk if mode=='fixed' else min(risk, room-150)
            n=min(30,int(r//(2*stop)))
            while n>0 and n*(2*stop)+n*2.4>room-150: n-=1
            if n==0: continue
            tgt=tm*stop if mode=='fixed' else (need+n*2.4)/(2*n)
            pts=trade(d,coins[d],stop,tgt)
            bal+=pts*2*n-n*2.4
            if bal<=-2000: res='BREACH'; break
            if bal>=3000: res='PASS'; break
        out.append(res)
    v=pd.Series(out).value_counts(normalize=True)
    return 100*v.get('PASS',0), 100*v.get('BREACH',0)
starts=D[:-25:3]
h1=[s for s in starts if s.year<=2020]; h2=[s for s in starts if s.year>=2021]
rows=[]
cfgs=[('fixed',750,2.0),('fixed',750,3.0),('fixed',1000,2.0),('fixed',1500,2.0),
      ('bold',1000,0),('bold',1500,0),('bold',1850,0),('bold',99999,0)]
for W in (10,21):
    for m,r,tm in cfgs:
        a=[sim(starts,W,m,r,tm,s)[0] for s in range(3)]
        x1=np.mean([sim(h1,W,m,r,tm,s)[0] for s in range(3)]); x2=np.mean([sim(h2,W,m,r,tm,s)[0] for s in range(3)])
        br=sim(starts,W,m,r,tm,0)[1]
        rows.append((W,m,r,tm,round(np.mean(a),1),round(min(a),1),round(max(a),1),round(x1,1),round(x2,1),round(br,1)))
        print(rows[-1],flush=True)
pd.DataFrame(rows,columns=['W','mode','risk','tm','pass','min','max','15-20','21-25','breach']).to_csv('/home/claude/work_bold.csv',index=False)
