"""Nasdaq-100 changes (13 Dec 2026, run G). NEW data: Wikipedia Nasdaq-100 page, revision of 29 Dec 2025 (oldid 1330182941),
changes table 2007-2025 (ndx_changes_wiki.csv). Annual reconstitution (December) adds/removals are announced on the
evening of the 2nd Friday of December (rule-based) and effective on the Monday after the 3rd Friday.
Windows (excess vs QQQ, %, no costs): ann = close of the announcement Friday -> close of the last day before effective
(what a trader could hold after the news); post = effective-eve close -> +20 trading days."""
import pandas as pd, numpy as np, yfinance as yf
c=pd.read_csv('research/mission/ndx_changes_wiki.csv'); c['d']=pd.to_datetime(c.Date,errors='coerce')
c['annual']=c.Reason.astype(str).str.contains('annual',case=False)
ev=[]
for x in c.itertuples():
    for side,t in [('add',x.Added_Ticker),('del',x.Removed_Ticker)]:
        if isinstance(t,str) and t.strip(): ev.append(dict(d=x.d,side=side,sym=t.strip().replace('.','-'),annual=x.annual))
E=pd.DataFrame(ev); E=E[E.d>='2007-01-01']
px=yf.download(sorted(E.sym.unique())+['QQQ'],start='2006-06-01',auto_adjust=True,progress=False)['Close']
q=px['QQQ']; rows=[]
for x in E.itertuples():
    if x.sym not in px: continue
    s=px[x.sym].dropna()
    if len(s)<60: continue
    i=s.index.searchsorted(x.d)
    if i<8 or i+20>=len(s) or abs((s.index[i]-x.d).days)>4: continue
    # announcement Friday = 2nd Friday of December for annual changes; else unknown -> use -6 trading days
    if x.annual:
        dec=pd.date_range(f'{x.d.year}-12-01',f'{x.d.year}-12-31',freq='W-FRI'); a=dec[1]
        ia=s.index.searchsorted(a,side='right')-1
    else: ia=i-6
    ex=lambda j0,j1: ((s.iloc[j1]/s.iloc[j0]-1)-(q.loc[s.index[j1]]/q.loc[s.index[j0]]-1))*100
    if ia<1 or ia>=i-1: continue
    rows.append(dict(d=x.d,side=x.side,sym=x.sym,annual=x.annual,ann=ex(ia,i-1),post=ex(i-1,i+19),n_ann=i-1-ia))
D=pd.DataFrame(rows); D.to_csv('research/mission/ndx_recon_events.csv',index=False)
t=lambda v: v.mean()/v.std()*np.sqrt(len(v)) if len(v)>2 else np.nan
out=['# Nasdaq-100 changes: drift after the announcement and after the effective date (13 Dec 2026, run G)\n',f'{len(D)} events with prices. Excess vs QQQ %, no costs. ann window ~5 trading days (annual recon: 2nd-Friday close -> eve of effective).\n','| type | side | half | n | ann window | t | post 20d | t |','|---|---|---|---|---|---|---|---|']
for ann in [True,False]:
    for side in ['add','del']:
        for lo,hi in [('2007','2016'),('2017','2025')]:
            s=D[(D.annual==ann)&(D.side==side)&(D.d>=lo)&(D.d<=hi+'-12-31')]
            out.append(f"| {'annual Dec' if ann else 'other'} | {side} | {lo}-{hi} | {len(s)} | {s.ann.mean():+.2f} | {t(s.ann):+.2f} | {s.post.mean():+.2f} | {t(s.post):+.2f} |")
open('research/mission/m3_ndx_recon.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
