"""Stock-split drift (13 Dec 2026, run G). New data: yfinance split history for the 346 PEAD names.
Event = split ex-date (announcement dates not in data; ex-date drift is the tradable, known-in-advance version).
Entry close of ex-date -1 (buy before) and ex-date; excess vs SPY over 5/20/60 days, after 0.10% round trip."""
import json, numpy as np, pandas as pd, yfinance as yf, time
d=json.load(open('research/brute/live_tomorrow.json'))
names=sorted(set(sum([s['symbols'] for s in d['strategies'] if s['id'] in ('pead','peadw')],[])))
px=yf.download(names+['SPY'],start='2000-01-01',progress=False,auto_adjust=True,threads=True)['Close']
ev=[]
for n in names:
    for k in range(3):
        try: sp=yf.Ticker(n).splits; break
        except Exception: time.sleep(1); sp=pd.Series(dtype=float)
    for dt,r in sp.items():
        dt=pd.Timestamp(dt).tz_localize(None).normalize()
        if r>1 and dt>=pd.Timestamp('2001-01-01'): ev.append((n,dt,r))
print('events',len(ev))
spy=px['SPY']; rows=[]
for n,dt,r in ev:
    s=px[n].dropna()
    if dt not in s.index: continue
    i=s.index.get_loc(dt)
    for lag,lab in [(-1,'pre'),(0,'ex')]:
        j=i+lag
        if j<1 or j+60>=len(s): continue
        rec=dict(name=n,date=dt,ratio=r,entry=lab)
        for h in (5,20,60):
            a=s.iloc[j+h]/s.iloc[j]-1; b=spy.loc[s.index[j+h]]/spy.loc[s.index[j]]-1
            rec[f'x{h}']=a-b-0.001
        # announcement-run-up proxy: 20d before
        rec['run']=s.iloc[j]/s.iloc[max(j-20,0)]-1-(spy.loc[s.index[j]]/spy.loc[s.index[max(j-20,0)]]-1)
        rows.append(rec)
df=pd.DataFrame(rows)
out=['# Stock-split drift, 346 PEAD names, yfinance splits (13 Dec 2026, run G)\n',
     f'Events with prices: {df[df.entry=="ex"].shape[0]}. Excess vs SPY after 0.10% round trip; t = mean/se (month-clustered).\n',
     '| entry | period | n | x5 % (t) | x20 % (t) | x60 % (t) | prior 20d excess % |','|---|---|---|---|---|---|---|']
for e in ('pre','ex'):
    for lo,hi in [('2001','2012'),('2013','2026')]:
        sub=df[(df.entry==e)&(df.date>=lo)&(df.date<=hi+'-12-31')]
        cells=[]
        for h in (5,20,60):
            g=sub.groupby(sub.date.dt.to_period('M'))[f'x{h}'].mean()
            t=g.mean()/g.std()*np.sqrt(len(g)) if len(g)>2 else np.nan
            cells.append(f'{sub[f"x{h}"].mean()*100:+.2f} ({t:+.1f})')
        out.append(f'| {e} | {lo}-{hi} | {len(sub)} | '+' | '.join(cells)+f' | {sub.run.mean()*100:+.1f} |')
open('research/mission/m3_split_drift.md','w').write('\n'.join(out)+'\n')
print('\n'.join(out))
