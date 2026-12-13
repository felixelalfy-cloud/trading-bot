"""PEAD late entry: if the engine misses the reaction-day 15:50 entry (engine down, workflows off), is a catch-up entry
k days later still worth it? Live rule events (gap>=5%, held, surprise>0) on the 346 live names; excess vs SPY from the close of
day k (0 = reaction day = live) to the close of day 40 (same exit date as live). Cost 0.10% round trip. Periods 2004-12/13-19/20-26."""
import pandas as pd, numpy as np
px=pd.read_parquet('/tmp/claude-0/px/close.parquet'); idx=px.index
ev=pd.concat([pd.read_csv('research/mission/pead_events.csv').assign(u='107'),pd.read_csv('research/mission/pead_events_wide.csv').assign(u='wide')])
ev['day']=pd.to_datetime(ev.day); ev=ev[(ev.gap>=5)&ev.held.astype(bool)&(ev.surprise>0)&(ev.day.dt.year>=2004)]
rows=[]
for e in ev.itertuples():
    if e.sym not in px: continue
    i=idx.searchsorted(e.day)
    if i>=len(idx)-41 or idx[i]!=e.day: continue
    p=px[e.sym].values; s=px['SPY'].values; d={}
    for k in (0,1,2,3,5,10):
        d[k]=((p[i+40]/p[i+k])-(s[i+40]/s[i+k]))*100-0.10
    rows.append(dict(day=e.day,u=e.u,strong=(e.gap>=10)|(e.surprise>=10),**{f'k{k}':v for k,v in d.items()}))
o=pd.DataFrame(rows)
L=['# PEAD late (catch-up) entry: excess vs SPY to day 40, after 0.10% cost','',f'{len(o)} live-rule events.','',
   '| period | n | k=0 (live) | k=1 | k=2 | k=3 | k=5 | k=10 | t(k=3) |','|---|---|---|---|---|---|---|---|---|']
for a,b in [(2004,2012),(2013,2019),(2020,2026),(2004,2026)]:
    s=o[(o.day.dt.year>=a)&(o.day.dt.year<=b)]
    g=s.groupby(s.day.dt.to_period('Q')).k3.mean(); t=g.mean()/g.std()*np.sqrt(len(g))
    L.append(f'| {a}-{b} | {len(s)} | '+' | '.join(f'{s[f"k{k}"].mean():+.2f}' for k in (0,1,2,3,5,10))+f' | {t:.2f} |')
s=o[o.strong]; L.append(f'| strong only 2004-26 | {len(s)} | '+' | '.join(f'{s[f"k{k}"].mean():+.2f}' for k in (0,1,2,3,5,10))+' | |')
open('research/mission/pead_late_entry.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
