"""Earnings spillover to peers (Thomas-Zhang style): after a big earnings-day gap (|gap|>=5%, held) in one of the
346 live names, do its 10 most-correlated peers (252d daily returns before the event) drift the same way over the
next 20 trading days (entry at the event-day close)? Excess vs SPY. Month-clustered t. Periods 2004-12/13-19/20-26."""
import pandas as pd, numpy as np
px=pd.read_parquet('/tmp/claude-0/px/close.parquet'); r=px.pct_change()
ev=pd.concat([pd.read_csv('research/mission/pead_events.csv'),pd.read_csv('research/mission/pead_events_wide.csv')])
ev['day']=pd.to_datetime(ev.day); ev=ev[(ev.day.dt.year>=2004)&ev.held.astype(bool)&(ev.gap.abs()>=5)].dropna(subset=['gap'])
idx=px.index; uni=[c for c in px.columns if c not in('SPY','QQQ')]
fwd=(px.shift(-20)/px-1).sub(px['SPY'].shift(-20)/px['SPY']-1,axis=0)  # 20d excess from close t
base=fwd[uni].stack().groupby(level=0).mean()   # all-stock mean per day (baseline)
rows=[]
for e in ev.itertuples():
    if e.sym not in px.columns: continue
    i=idx.searchsorted(e.day)
    if i<260 or i>=len(idx)-21 or idx[i]!=e.day: continue
    w=r.iloc[i-252:i][uni]; w=w.loc[:,w.notna().sum()>=200]
    if e.sym not in w: continue
    c=w.corrwith(w[e.sym]).drop(e.sym).nlargest(10)
    pf=fwd.iloc[i][c.index].mean()-base.iloc[i]
    rows.append(dict(day=e.day,sym=e.sym,gap=e.gap,peer=pf*100,own=fwd.iloc[i][e.sym]*100))
o=pd.DataFrame(rows); o['sgn']=np.sign(o.gap); o['sig']=o.peer*o.sgn  # long peers after up gap, short after down gap
L=['# Earnings spillover to the 10 most-correlated peers (346 live names)','',f'{len(o)} events with |gap|>=5% and held.','',
   '| period | side | n | peer 20d excess vs all-stock mean % | month-clustered t |','|---|---|---|---|---|']
def ct(s,d):
    g=s.groupby(d.dt.to_period('M')).mean(); return g.mean()/g.std()*np.sqrt(len(g))
for a,b in [(2004,2012),(2013,2019),(2020,2026)]:
    s=o[(o.day.dt.year>=a)&(o.day.dt.year<=b)]
    for side,q in [('up gap',s[s.sgn>0]),('down gap',s[s.sgn<0]),('signed L/S',s)]:
        col=q.sig if side=='signed L/S' else q.peer
        L.append(f'| {a}-{b} | {side} | {len(q)} | {col.mean():+.2f} | {ct(col,q.day):.2f} |')
open('research/mission/m3_peer_spill.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
