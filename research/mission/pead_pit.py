"""PEAD survivorship check with point-in-time S&P 500 membership (13 Dec 2026, run G).
Today's large caps include stocks that only JOINED the S&P 500 after strong runs; their earlier earnings events sit in the
'pre-membership' part of the sample, where survivorship bias is strongest. Wikipedia 'Date added' (current list) splits
each rule-fired event into: member at the event vs joined later. Edge = x40 minus the same stock's any-day 40d excess
in the same state (member / not yet) - so each group gets its own survivorship baseline. Quarter-clustered t."""
import pandas as pd, numpy as np, yfinance as yf
mem=pd.read_csv('research/mission/sp500_members_wiki.csv'); mem['sym']=mem.Symbol.str.replace('.','-',regex=False)
added=dict(zip(mem.sym,pd.to_datetime(mem['Date added'],errors='coerce')))
evs=[]
for f,lab in [('research/mission/pead_events.csv','live107'),('research/mission/pead_events_wide.csv','wide239')]:
    e=pd.read_csv(f,parse_dates=['day']).dropna(subset=['x40']); e['set']=lab; evs.append(e)
ev=pd.concat(evs)
ev=ev[(ev.gap>=5)&(ev.held)&(ev.surprise>0)].copy()
ev['strong']=(ev.gap>=10)|(ev.surprise>=10)
ev['added']=ev.sym.map(added)
ev=ev.dropna(subset=['added'])
ev['member']=ev.day>=ev.added
syms=sorted(ev.sym.unique())
px=yf.download(syms+['SPY'],start='2003-06-01',progress=False,auto_adjust=True)['Close']
fx=(px.shift(-40)/px-1).sub(px['SPY'].shift(-40)/px['SPY']-1,axis=0)*100   # any-day 40d excess, %
per=lambda d: '04-12' if d.year<=2012 else ('13-19' if d.year<=2019 else '20-26')
base={}
for s in syms:
    if s not in fx: continue
    a=added.get(s); x=fx[s].dropna()
    for p,lo,hi in [('04-12','2004','2012'),('13-19','2013','2019'),('20-26','2020','2026')]:
        xx=x[lo:hi]
        base[(s,p,True)]=xx[xx.index>=a].mean(); base[(s,p,False)]=xx[xx.index<a].mean()
ev['per']=ev.day.map(per)
ev['base']=[base.get((r.sym,r.per,r.member),np.nan) for r in ev.itertuples()]
ev['edge']=ev.x40-ev.base; ev['q']=ev.day.dt.to_period('Q')
out=['# PEAD with point-in-time S&P 500 membership (13 Dec 2026, run G)\n',
     'Rule-fired events (gap>=5%, held, beat). member = event on/after the Wikipedia "Date added". x40 = 40d excess vs SPY (%); base = same stock any-day 40d excess in the same state and period; edge = x40 - base. Quarter-clustered t on edge.\n',
     '| set | events | state | period | n | x40 | base | edge | t_cl |','|---|---|---|---|---|---|---|---|---|']
for st in ['live107','wide239']:
  for strong,lab in [(None,'all fired'),(True,'strong')]:
    for m in [True,False]:
      for p in ['04-12','13-19','20-26']:
        s=ev[(ev.set==st)&(ev.member==m)&(ev.per==p)]
        if strong: s=s[s.strong]
        s=s.dropna(subset=['edge'])
        if len(s)<5: out.append(f'| {st} | {lab} | {"member" if m else "not yet"} | {p} | {len(s)} | | | | |'); continue
        g=s.groupby('q').edge.mean(); t=g.mean()/g.std()*np.sqrt(len(g)) if len(g)>2 else np.nan
        out.append(f'| {st} | {lab} | {"member" if m else "not yet"} | {p} | {len(s)} | {s.x40.mean():+.2f} | {s.base.mean():+.2f} | {s.edge.mean():+.2f} | {t:+.2f} |')
open('research/mission/pead_pit.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
