"""Static-floor pass sim for the eval_signal rules: $600 risk/trade (contracts = floor(600/(stop*2+2.4)), min 1 if <= $750),
guard n*(stop*2+2.4) <= room-150, +$3,000 target, $48k static floor (= $2,000 room), 21 trading days, starts every 3 days 2015-2025.
Variants: all signals | with-gap only | coin-flip direction (one coin per day, same stops, 3 seeds)."""
import sys; sys.path.insert(0,'research/worker')
from signal_gate import *
b=load_hf(); h=run(b)
# need stop pts per trade for sizing -> recompute approx: R*stop = pts; store stop via rerun with extra field
h['dt']=pd.to_datetime(h.day); D=sorted(h.day.unique())
allD=sorted(set(pd.read_parquet('/home/claude/data/nq5_rth.parquet').index.date))
def sim(sub, coin=None, yrs=(2015,2025)):
    by={d:g for d,g in sub.groupby('day')}; res=[]
    for s0 in range(20,len(allD)-21,3):
        if not (yrs[0]<=allD[s0].year<=yrs[1]): continue
        bal=0.0; out='time'
        for d in allD[s0:s0+21]:
            if d not in by: continue
            for _,t in by[d].iterrows():
                room=2000+bal; per=t.st*2+2.4; n=int(600//per)
                if n==0 and per<=750: n=1
                n=min(n,30)
                while n>0 and n*per>room-150: n-=1
                if n==0: continue
                R=t.R if coin is None or coin[d]>0 else t.Rrev
                bal+=n*R*t.st*2   # R already net of cost in pts
                if bal<=-2000: out='fail'; break
                if bal>=3000: out='pass'; break
            if out!='time': break
        res.append(out)
    r=pd.Series(res).value_counts(normalize=True)*100
    return f"pass {r.get('pass',0):.1f}% fail {r.get('fail',0):.1f}% (n{len(res)})"
print('all signals     ', sim(h))
print('with gap only   ', sim(h[h.withgap]))
print('TREND11 w/gap + ORB all', sim(h[(h.setup=='ORB30')|h.withgap]))
print('ORB w/gap + TREND11 all', sim(h[(h.setup=='TREND11')|h.withgap]))
rng=np.random.default_rng
for sd in [1,2,3,4,5]:
    c={d:rng(sd).choice([-1,1]) for d in allD}
    cc=dict(zip(allD,rng(sd).choice([-1,1],len(allD))))
    print('coin all seed',sd, sim(h,cc), '| coin with-gap days', sim(h[h.withgap],cc))
for lo,hi in [(2015,2020),(2021,2025)]:
    print(lo,hi,'all',sim(h,yrs=(lo,hi)),'| with gap',sim(h[h.withgap],yrs=(lo,hi)),'| ORB w/gap+T11 all',sim(h[(h.setup=='TREND11')|h.withgap],yrs=(lo,hi)))
