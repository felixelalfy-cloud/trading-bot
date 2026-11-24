"""ES 2020-11..2024-07 independent check of signal_gate (ORB30 / TREND11 by gap side). Cost 0.5 pt, min stop 1.25 pt, roll days dropped."""
import sys; sys.path.insert(0,'research/worker')
import signal_gate as sg, pandas as pd, numpy as np
x=pd.read_parquet('/home/claude/data/es/es_continuous_1m.parquet')
x.index=x.index.tz_convert('America/New_York'); r=x.between_time('09:30','15:59')
inst=r.instrument_id.groupby(r.index.date).first()
b=r.resample('5min',label='left',closed='left').agg({'open':'first','high':'max','low':'min','close':'last','volume':'sum'}).dropna()
sg.COST=0.5
src=open('research/worker/signal_gate.py').read()
h=sg.run(b)
roll={d for d,p in zip(inst.index[1:],inst.index[:-1]) if inst[d]!=inst[p]}
h=h[~h.day.isin(roll)]
h['y']=pd.to_datetime(h.day).dt.year
for s in ['ORB30','TREND11']:
    for w in [None,True,False]:
        g=h[h.setup==s] if w is None else h[(h.setup==s)&(h.withgap==w)]
        y=g.groupby('y').R.mean(); m=g.R.mean(); t=m/(g.R.std()/np.sqrt(len(g)))
        print(s,{None:'all',True:'with',False:'against'}[w],f'n{len(g)} {m:+.3f}R t{t:+.1f} yrs+ {(y>0).sum()}/{len(y)}',' '.join(f'{k%100}:{v:+.2f}' for k,v in y.items()))
