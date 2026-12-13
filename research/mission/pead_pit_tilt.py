"""PIT check of the live PEAD size tilt (strong 10% / weak 5%) on member-at-event events only (13 Dec 2026, run G)."""
import pandas as pd, numpy as np, yfinance as yf
mem=pd.read_csv('research/mission/sp500_members_wiki.csv'); mem['sym']=mem.Symbol.str.replace('.','-',regex=False)
added=dict(zip(mem.sym,pd.to_datetime(mem['Date added'],errors='coerce')))
out=['# PEAD strong-vs-weak tilt, point-in-time members only (13 Dec 2026, run G)\n','Rule-fired events while already an S&P 500 member; x40 % vs SPY; strong = gap>=10% or beat>=10%. Diff t = quarter-clustered (strong minus weak per quarter).\n','| set | period | strong n | strong x40 | weak n | weak x40 | diff | t_cl |','|---|---|---|---|---|---|---|---|']
for f,lab in [('research/mission/pead_events.csv','live107'),('research/mission/pead_events_wide.csv','wide239')]:
    e=pd.read_csv(f,parse_dates=['day']).dropna(subset=['x40']); e=e[(e.gap>=5)&(e.held)&(e.surprise>0)].copy()
    e['added']=e.sym.map(added); e=e[e.day>=e.added]; e['strong']=(e.gap>=10)|(e.surprise>=10); e['q']=e.day.dt.to_period('Q')
    for lo,hi in [('2004','2012'),('2013','2019'),('2020','2026')]:
        s=e[(e.day>=lo)&(e.day<=hi+'-12-31')]; a=s[s.strong]; b=s[~s.strong]
        g=s.groupby('q').apply(lambda x: x[x.strong].x40.mean()-x[~x.strong].x40.mean()).dropna()
        t=g.mean()/g.std()*np.sqrt(len(g)) if len(g)>2 else np.nan
        out.append(f'| {lab} | {lo}-{hi} | {len(a)} | {a.x40.mean():+.2f} | {len(b)} | {b.x40.mean():+.2f} | {a.x40.mean()-b.x40.mean():+.2f} | {t:+.2f} |')
open('research/mission/pead_pit_tilt.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
