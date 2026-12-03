"""3 Dec 2026 night: Felix's ORB 30 rule on FOMC DECISION DAYS (next: Wed 9 Dec, decision 14:00 NY = 20:00 Berlin,
AFTER his 15:30-17:30 Berlin window) and on the day BEFORE / AFTER. Engine = orb_width.run (10-yr NQ 5m, cap 0.0615 ATR10,
3R, hold, cost 1.2 pts) exactly as orb_nfp.py. FOMC dates from research/regime/strictness.py."""
import sys, re, pandas as pd, numpy as np, datetime as dt
src=open('/home/claude/trading-bot/research/worker/orb_width.py').read().split("b=pd.read_parquet")[0]
exec(src)
F=set(re.search(r'FOMC = set\("""(.*?)"""', open('/home/claude/trading-bot/research/regime/strictness.py').read(), re.S).group(1).split())
F={dt.date.fromisoformat(s) for s in F}
b=pd.read_parquet('/home/claude/data/nq5_rth.parquet')
BY={d:g for d,g in b.groupby(b.index.date) if len(g)>=40}
R=run(BY, lambda atr:0.0615*atr, lambda atr:0.015*atr, '10-yr NQ (cap 0.0615 ATR)')
D=sorted(BY); pos={d:i for i,d in enumerate(D)}
before={D[pos[d]-1] for d in F if d in pos and pos[d]>0}; after={D[pos[d]+1] for d in F if d in pos and pos[d]+1<len(D)}
R['fomc']=[d in F for d in R.d]; R['pre']=[d in before for d in R.d]; R['post']=[d in after for d in R.d]
hv=R.atrp>=R.atrp.quantile(0.8); sp=R.yr<=2020
for lab,m in [('all days',R.R==R.R),('FOMC day',R.fomc),('day before FOMC',R.pre),('day after FOMC',R.post),
              ('other days',~(R.fomc|R.pre|R.post)),('hv all',hv),('hv FOMC',hv&R.fomc)]: show(R,m,lab,sp)
print('FOMC days in data', sum(d in pos for d in F), '| with ORB trade', R.fomc.sum())
# morning range (9:30-11:30) on FOMC days vs others, ATR units
rng={d:BY[d].high.max()-BY[d].low.min() for d in D}
mr={d:(lambda g:g.high.max()-g.low.min())(BY[d][BY[d].index.strftime('%H:%M')<'11:30']) for d in D}
atr={D[i]:np.mean([rng[p] for p in D[i-10:i]]) for i in range(10,len(D))}
o=pd.DataFrame([(d,mr[d]/atr[d],d in F,d in before) for d in atr],columns=['d','morning','fomc','pre'])
print('median 9:30-11:30 range / ATR10:', o.groupby(['fomc','pre']).morning.median().round(3).to_dict())
