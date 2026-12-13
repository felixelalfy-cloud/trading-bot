"""S&P 500 deletions (still-listed names): rebound after the index-fund selling close? (13 Dec 2026, run G)
Dates: Dec 2025 Wikipedia changes table; tickers removed 2005-2025 and not in today's index, with yfinance prices
(ticker reuse possible). Excess vs SPY from the close before the effective date (index funds sell there). Halves 2005-14 / 2015-25."""
import pandas as pd, numpy as np, yfinance as yf
r=pd.read_csv('research/mission/sp500_removed_2005_2025.csv',parse_dates=['d']); r['sym']=r.Removed_Ticker.astype(str).str.replace('.','-',regex=False)
r['mcap']=r.Reason.astype(str).str.contains('capitaliz',case=False)
px=yf.download(sorted(r.sym.unique())+['SPY'],start='2004-06-01',auto_adjust=True,progress=False)['Close']
spy=px['SPY']; rows=[]
for x in r.itertuples():
    if x.sym not in px: continue
    s=px[x.sym].dropna()
    if len(s)<300: continue
    i=s.index.searchsorted(x.d)
    if i<6 or i+60>=len(s) or abs((s.index[i]-x.d).days)>5: continue
    ex=lambda j0,j1: ((s.iloc[j1]/s.iloc[j0]-1)-(spy.loc[s.index[j1]]/spy.loc[s.index[j0]]-1))*100
    rows.append(dict(sym=x.sym,d=x.d,mcap=x.mcap,pre=ex(i-6,i-1),p5=ex(i-1,i+4),p20=ex(i-1,i+19),p60=ex(i-1,i+59)))
D=pd.DataFrame(rows)
out=['# S&P 500 deletions (still listed) around the effective date (13 Dec 2026, run G)\n',f'{len(D)} deletions with prices. Excess vs SPY %, no costs; t = mean/se.\n','| half | subset | n | pre (-5..-1) | post 0..5 | post 0..20 | post 0..60 | t20 | t60 |','|---|---|---|---|---|---|---|---|---|']
t=lambda v: v.mean()/v.std()*np.sqrt(len(v)) if len(v)>2 else np.nan
for lo,hi in [('2005','2014'),('2015','2025')]:
    for lab,s in [('all',D),('market-cap reason',D[D.mcap])]:
        s=s[(s.d>=lo)&(s.d<=hi+'-12-31')]
        out.append(f'| {lo}-{hi} | {lab} | {len(s)} | {s.pre.mean():+.2f} | {s.p5.mean():+.2f} | {s.p20.mean():+.2f} | {s.p60.mean():+.2f} | {t(s.p20):+.2f} | {t(s.p60):+.2f} |')
open('research/mission/m3_sp500_dels.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
