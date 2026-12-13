import pandas as pd, numpy as np
si=pd.read_csv('research/mission/short_interest_finra.csv.gz',parse_dates=['settlementDate'])
si['sym']=si.symbolCode.str.replace('.','-',regex=False)
si=si.sort_values('settlementDate')
si['avail']=si.settlementDate+pd.Timedelta(days=10)
si['dtc']=si.daysToCoverQuantity; si['chg']=si.changePercent
out=['# PEAD x FINRA short interest (13 Dec 2026, run G)\n','Data: FINRA consolidatedShortInterest API (api.finra.org, free, 2020-26, twice a month), lagged 10 days after settlement (publication). x40 = 40d excess vs SPY (%) from the event file. Quarter-clustered t.\n']
def tcl(s,keys):
    g=s.groupby(keys).mean(); return g.mean()/g.std()*np.sqrt(len(g)) if len(g)>2 else np.nan
for f,lab in [('research/mission/pead_events.csv','live 107'),('research/mission/pead_events_wide.csv','wide 239')]:
    ev=pd.read_csv(f,parse_dates=['day']).dropna(subset=['x40'])
    ev=ev[ev.day>='2018-02-01'].sort_values('day')
    m=pd.merge_asof(ev,si[['sym','avail','dtc','chg']].sort_values('avail'),left_on='day',right_on='avail',by='sym',direction='backward',tolerance=pd.Timedelta(days=40)).dropna(subset=['dtc'])
    m['q']=m.day.dt.to_period('Q')
    for sel_lab,sel in [('all |gap|>=5 up events',(m.gap>=5)),('rule fired (gap>=5, held, surprise>0)',(m.gap>=5)&(m.held)&(m.surprise>0))]:
        s=m[sel].copy()
        for var in ['dtc','chg']:
            s['b']=pd.qcut(s[var].rank(method='first'),3,labels=['low','mid','high'])
            out.append(f'\n## {lab}, {sel_lab}, split by {var} (n {len(s)})\n')
            out.append('| period | low x40 (n) | mid | high | high-low | t_cl |'); out.append('|---|---|---|---|---|---|')
            for lo,hi in [('2018-02','2022-06'),('2022-06','2026-12')]:
                p=s[(s.day>=lo)&(s.day<hi)]
                a=p.groupby('b',observed=False).x40.agg(['mean','count'])
                d=p.copy(); d['v']=np.where(d.b=='high',1,np.where(d.b=='low',-1,0))*d.x40
                dd=d[d.b!='mid'].groupby('q').apply(lambda g: g[g.b=='high'].x40.mean()-g[g.b=='low'].x40.mean()).dropna()
                t=dd.mean()/dd.std()*np.sqrt(len(dd)) if len(dd)>2 else np.nan
                out.append(f"| {lo}..{hi} | {a.loc['low','mean']:+.2f} ({a.loc['low','count']}) | {a.loc['mid','mean']:+.2f} | {a.loc['high','mean']:+.2f} ({a.loc['high','count']}) | {a.loc['high','mean']-a.loc['low','mean']:+.2f} | {t:+.2f} |")
open('research/mission/pead_short_interest.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
