"""S&P 500 additions: drift around the effective date (13 Dec 2026, run G). Dates: Wikipedia changes table (Dec 2025
revision, sp500_changes_wiki.csv), 2005-2025. Announcement dates unknown (usually ~5 trading days before effective).
Excess vs SPY (%): pre = close -5 -> close -1 (contains the announcement), post windows from the effective-day close
(-1 close = the index-fund buying close). Ticker reuse can add noise. Halves 2005-14 / 2015-25."""
import pandas as pd, numpy as np, yfinance as yf
c=pd.read_csv('research/mission/sp500_changes_wiki.csv'); c['d']=pd.to_datetime(c['Effective Date'],errors='coerce')
a=c[(c.d>='2005-01-01')&c.Added_Ticker.notna()].copy(); a['sym']=a.Added_Ticker.astype(str).str.replace('.','-',regex=False)
px=yf.download(sorted(a.sym.unique())+['SPY'],start='2004-06-01',auto_adjust=True,progress=False)['Close']
spy=px['SPY']; rows=[]
for x in a.itertuples():
    if x.sym not in px: continue
    s=px[x.sym].dropna()
    if len(s)<100: continue
    i=s.index.searchsorted(x.d)          # first trading day on/after effective date
    if i<6 or i+60>=len(s): continue
    ex=lambda j0,j1: ((s.iloc[j1]/s.iloc[j0]-1)-(spy.loc[s.index[j1]]/spy.loc[s.index[j0]]-1))*100
    rows.append(dict(sym=x.sym,d=x.d,pre=ex(i-6,i-1),p5=ex(i-1,i+4),p20=ex(i-1,i+19),p60=ex(i-1,i+59),mcap='capitaliz' in str(x.Reason).lower()))
D=pd.DataFrame(rows)
out=['# S&P 500 additions around the effective date (13 Dec 2026, run G)\n',f'{len(D)} additions with prices (2005-2025). Excess vs SPY %, no costs. t = mean/se (events ~independent).\n','| half | n | pre (-5..-1) | post 0..5 | post 0..20 | post 0..60 | t post20 | t post60 |','|---|---|---|---|---|---|---|---|']
for lo,hi in [('2005','2014'),('2015','2025')]:
    s=D[(D.d>=lo)&(D.d<=hi+'-12-31')]
    t=lambda v: v.mean()/v.std()*np.sqrt(len(v))
    out.append(f'| {lo}-{hi} | {len(s)} | {s.pre.mean():+.2f} | {s.p5.mean():+.2f} | {s.p20.mean():+.2f} | {s.p60.mean():+.2f} | {t(s.p20):+.2f} | {t(s.p60):+.2f} |')
open('research/mission/m3_sp500_adds.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
