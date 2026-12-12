"""13 Dec 2026 (worker): Treasury auction cycle (Lou-Yan-Zhang 2013) for TLT. Auction dates = all 30-year bond auctions incl.
reopenings (TreasuryDirect TA_WS 'auctioned' list; fiscaldata.treasury.gov auctions_query, all 30y incl. reopenings). Fixed in advance: return days -4..0 (into the
auction-day close; prices fall before supply) vs +1..+3 (recover) vs all other days. 2013-19 / 2020-26.
Data file: auction_dates_30y.csv (dates only)."""
import pandas as pd, numpy as np, yfinance as yf, json, os
if not os.path.exists('auction_dates_30y.csv'):
    d=pd.DataFrame(json.load(open('/tmp/claude-0/td/bond.json')))
    d=d[d.securityTerm.str.startswith('29-Year')|(d.securityTerm=='30-Year')]
    pd.Series(sorted(pd.to_datetime(d.competitiveAuctionCloseDate).dt.date.unique()),name='date').to_csv('auction_dates_30y.csv',index=False)
A=pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date)
px=yf.download(['TLT','IEF'],start='2005-10-01',auto_adjust=True,progress=False)['Close']; r=px.pct_change().dropna(); idx=r.index
lab=pd.Series('other',index=idx)
for a in A:
    i=idx.searchsorted(a)
    if i>=len(idx) or idx[i]!=a: continue
    lab.iloc[max(0,i-4):i+1]='pre'; lab.iloc[i+1:i+4]=lab.iloc[i+1:i+4].where(lab.iloc[i+1:i+4]=='pre','post')
rows=[]
for s in r:
    for per,(a,b) in {'06-12':('2006','2012'),'13-19':('2013','2019'),'20-26':('2020','2026')}.items():
        rr=r[s][a:b]; L=lab[a:b]; o=rr[L=='other']
        for k in ['pre','post']:
            x=rr[L==k]; t=(x.mean()-o.mean())/np.sqrt(x.var()/len(x)+o.var()/len(o))
            rows.append(dict(sym=s,per=per,window=k,n=len(x),bp=round(x.mean()*1e4,1),other_bp=round(o.mean()*1e4,1),diff_t=round(t,2)))
R=pd.DataFrame(rows); print(R.to_string()); print('auctions used',len(A))
open('m3_auction_cycle.md','w').write('# Treasury 30y auction cycle in TLT/IEF (13 Dec 2026)\n\npre = days -4..0 (into auction close), post = +1..+3.\n\n'+R.to_markdown(index=False)+f'\n\nauctions: {len(A)} (fiscaldata API, 30y incl. reopenings)\n')
