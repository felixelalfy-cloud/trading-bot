"""30 Nov 2026 night: Felix's ORB 30 rule on JOBS-REPORT Fridays (jobs Fri 4 Dec 14:30 Berlin, before his 15:30 open).
Engine = orb_width.run (10-yr NQ 5m, cap 0.0615 ATR10 ~ his 40-pt cap, 3R, hold, cost 1.2 pts).
NFP day = first Friday of the month whose date >= 3 (when the 1st Friday is the 1st/2nd, BLS often moves to the 2nd Friday;
both versions shown). Question: on jobs Fridays should he skip, trade normally, or expect a bigger range?"""
import sys, pandas as pd, numpy as np, datetime as dt
sys.argv=['x']; import importlib.util
src=open('/home/claude/trading-bot/research/worker/orb_width.py').read().split("b=pd.read_parquet")[0]
exec(src)
b=pd.read_parquet('/home/claude/data/nq5_rth.parquet')
BY={d:g for d,g in b.groupby(b.index.date) if len(g)>=40}
R=run(BY, lambda atr:0.0615*atr, lambda atr:0.015*atr, '10-yr NQ (cap 0.0615 ATR)')
D=sorted(BY); rng={d:BY[d].high.max()-BY[d].low.min() for d in D}
orw={d:(lambda g:(g[g.index.strftime('%H:%M')<'10:00'].high.max()-g[g.index.strftime('%H:%M')<'10:00'].low.min()))(BY[d]) for d in D}
def nfp(d, strict):
    if d.weekday()!=4: return False
    if strict: return (d.day<=7 and d.day>=3) or (d.day in (8,9) and (d-dt.timedelta(7)).day in (1,2))
    return d.day<=7
R['fri']=[d.weekday()==4 for d in R.d]
R['nfp']=[nfp(d,True) for d in R.d]; R['nfp1']=[nfp(d,False) for d in R.d]
hv=R.atrp>=R.atrp.quantile(0.8); sp=R.yr<=2020
for lab,m in [('all days',R.R==R.R),('non-NFP days',~R.nfp),('other Fridays',R.fri&~R.nfp),('NFP (strict)',R.nfp),('NFP (any 1st Fri)',R.nfp1),
              ('hv all',hv),('hv NFP',hv&R.nfp),('hv non-NFP',hv&~R.nfp)]: show(R,m,lab,sp)
# opening-range size on NFP days vs others (in ATR units)
atr={D[i]:np.mean([rng[p] for p in D[i-10:i]]) for i in range(10,len(D))}
o=pd.DataFrame([(d,orw[d]/atr[d],rng[d]/atr[d],nfp(d,True)) for d in atr],columns=['d','or','day','nfp'])
print(o.groupby('nfp')[['or','day']].median().round(3))
print('NFP no-trade days (no break before 11:30):', sum(nfp(d,True) for d in atr)-R.nfp.sum(), 'of', sum(nfp(d,True) for d in atr))
