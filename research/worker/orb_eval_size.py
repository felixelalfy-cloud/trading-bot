"""20 Nov 2026: Felix's real eval = ORB 30, 40-pt cap, 3R, static floor $48k, target +$3,000, ~21 trading days (30 cal).
P(pass) by MNQ count, using R per day from (a) NQ 2015-25 high-vol days only (ATR% top quintile, like now) in sequence and (b) last 50 days (NQ=F 5m).
$ per trade = R x n x 40 pts x $2 - n x $1.90. One trade/day, stop trading at pass/fail; guard: n reduced so n*80+fees <= room-150."""
import pandas as pd, numpy as np, subprocess, io, sys
sys.argv=['x']; exec(open('research/worker/orb_long.py').read().split("R=pd.DataFrame(rows)")[0])
R=pd.DataFrame(rows); R['atrp_q']=pd.qcut(R.atrp,5,labels=False)
allday=pd.Series(0.0,index=DAYS[10:]); allday[R.d]=R.cap.values
hv=set(R[R.atrp_q==4].d)
def sim(seq,n0,N=21):
    bal=0
    for r in seq[:N]:
        n=n0
        while n>0 and n*80+n*1.9>bal+2000-150: n-=1
        if n==0: return 'dead'
        bal+=r*n*80-n*1.9
        if bal>=3000: return 'pass'
        if bal<=-2000: return 'fail'
    return 'timeout'
days=list(allday.index); 
def run(starts,ser,N):
    out={}
    for n in [2,3,4,6,8]:
        res=[sim(list(ser.iloc[i:i+N]),n,N) for i in starts]; s=pd.Series(res).value_counts(normalize=True)
        out[n]=f"pass {s.get('pass',0)*100:4.1f}% fail {s.get('fail',0)*100:4.1f}% dead {s.get('dead',0)*100:4.1f}%"
    return out
st=[i for i,d in enumerate(days[:-21]) if d in hv]
print('10-yr, starts on high-vol days, 21 days:',len(st))
for k,v in run(st,allday,21).items(): print(f'  {k} MNQ',v)
# coin-flip baseline: same days, random sign on R? (R asymmetric with 3R; flip side not possible from R) -> skip
# (b) last ~50 days, his exact rule (fixed 40-pt cap) via research/orb1119
src=open('research/orb1119/orb_filters.py').read().split('V={')[0]
ns={}; exec(src,ns)
rec=pd.Series({d:(ns['run'](d) or 0.0) for d in ns['DAYS'][1:]})
print('recent days',len(rec),'trades',(rec!=0).sum(),'avg R per trade',round(rec[rec!=0].mean(),2))
print('recent, every start with >=10 days left (window shortened to what exists):')
for n in [2,3,4,6,8]:
    res=[sim(list(rec.iloc[i:i+21]),n) for i in range(0,len(rec)-10)]; v=pd.Series(res).value_counts(normalize=True)
    print(f'  {n} MNQ pass {v.get("pass",0)*100:4.1f}% fail {v.get("fail",0)*100:4.1f}% dead {v.get("dead",0)*100:4.1f}% timeout {v.get("timeout",0)*100:4.1f}%  starts {len(res)}')
