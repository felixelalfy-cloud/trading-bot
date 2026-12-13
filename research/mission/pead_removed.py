"""PEAD on stocks REMOVED from the S&P 500 (2005-2025), using events while they were still members (13 Dec 2026, run G).
These are the losers missing from the current-member samples (survivorship). Wikipedia revision of Dec 2025
(oldid 1329075976) changes table -> sp500_changes_wiki.csv; removed tickers not in today's index -> 132 with yfinance
earnings history (ticker reuse possible for a few). Same rule as live: gap>=5%, held, beat; x40 vs SPY after 0.10%."""
import pandas as pd, numpy as np, yfinance as yf, pickle
c=pd.read_csv('research/mission/sp500_changes_wiki.csv'); c['d']=pd.to_datetime(c['Effective Date'],errors='coerce')
r=pd.read_csv('research/mission/sp500_removed_2005_2025.csv',parse_dates=['d'])
E=pickle.load(open('/tmp/claude-0/rm/earn.pkl','rb'))
ok=[s for s,v in E.items() if v is not None and len(v)>8]
px=yf.download(ok+['SPY'],start='2004-01-01',auto_adjust=True,progress=False)
O,C=px['Open'],px['Close']; spy=C['SPY']; idx=C.index
rows=[]
for s in ok:
    rem=r[r.Removed_Ticker.str.replace('.','-',regex=False)==s].d.max()
    add=c[(c.Added_Ticker.astype(str).str.replace('.','-',regex=False)==s)&(c.d<rem)].d.max()
    add=add if pd.notna(add) else pd.Timestamp('1900-01-01')
    e=E[s].dropna(subset=['Surprise(%)'])
    for ts,rr in e.iterrows():
        ts=pd.Timestamp(ts); d=ts.tz_localize(None).normalize() if ts.tzinfo else ts.normalize()
        if not (add<=d<rem): continue
        pos=idx.searchsorted(d,side='right' if ts.hour>=12 else 'left')
        if pos<=0 or pos+40>=len(idx): continue
        o,cc,pc=O[s].iloc[pos],C[s].iloc[pos],C[s].iloc[pos-1]
        if not (np.isfinite(o) and np.isfinite(cc) and np.isfinite(pc)) or not np.isfinite(C[s].iloc[pos+40]): continue
        rows.append(dict(sym=s,day=idx[pos],surprise=rr['Surprise(%)'],gap=(o/pc-1)*100,held=cc>o,
                         x40=((C[s].iloc[pos+40]/cc-1)-(spy.iloc[pos+40]/spy.iloc[pos]-1))*100-0.10))
ev=pd.DataFrame(rows); ev.to_csv('research/mission/pead_events_removed.csv',index=False)
ev['q']=ev.day.dt.to_period('Q'); ev['strong']=(ev.gap>=10)|(ev.surprise>=10)
fired=ev[(ev.gap>=5)&(ev.held)&(ev.surprise>0)]
out=['# PEAD on stocks later REMOVED from the S&P 500, events while still members (13 Dec 2026, run G)\n',
     f'{ev.sym.nunique()} removed names with events inside their membership; {len(ev)} events, {len(fired)} rule-fired. x40 % vs SPY after 0.10%. all = every event (baseline for these names).\n',
     '| period | all events n | all x40 | fired n | fired x40 | fired - all | t_cl (fired) | strong n | strong x40 |','|---|---|---|---|---|---|---|---|---|']
for lo,hi in [('2004','2012'),('2013','2019'),('2020','2026')]:
    a=ev[(ev.day>=lo)&(ev.day<=hi+'-12-31')]; f=fired[(fired.day>=lo)&(fired.day<=hi+'-12-31')]; st=f[f.strong]
    g=f.groupby('q').x40.mean(); t=g.mean()/g.std()*np.sqrt(len(g)) if len(g)>2 else np.nan
    out.append(f'| {lo}-{hi} | {len(a)} | {a.x40.mean():+.2f} | {len(f)} | {f.x40.mean():+.2f} | {f.x40.mean()-a.x40.mean():+.2f} | {t:+.2f} | {len(st)} | {st.x40.mean():+.2f} |')
open('research/mission/pead_removed.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
