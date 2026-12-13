"""Deeper check of the live 'auct' sleeve (short long Treasuries into 30y auctions) on 1979-2001, before every period used
(live rule found on 2003-26 data). Auction dates: fiscaldata.treasury.gov auctions_query (original term 30-Year, incl. reopenings).
Yields: FRED DGS30 (1977-2002). Window fixed as tested before: yield change over days -4..0 (into the auction close) vs average
5-day change. Positive = yields rise (bond prices fall) before auctions = the concession the sleeve shorts."""
import pandas as pd, numpy as np, requests, json, os
U='https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query'
f='/tmp/claude-0/ext/auct30_1979.json'
if not os.path.exists(f):
    rows=[];p=1
    while True:
        r=requests.get(U,params={'fields':'auction_date,security_term,original_security_term','filter':'auction_date:lte:2002-12-31,original_security_term:eq:30-Year','page[size]':1000,'page[number]':p},timeout=60).json()
        rows+=r['data']
        if p>=r['meta']['total-pages']: break
        p+=1
    json.dump(rows,open(f,'w'))
A=pd.DataFrame(json.load(open(f))); A=sorted(set(pd.to_datetime(A.auction_date)))
y=pd.read_csv('research/mission/fred_DGS30.csv',index_col=0,parse_dates=True).iloc[:,0].apply(pd.to_numeric,errors='coerce').dropna()*100
idx=y.index; ch5=(y-y.shift(5))  # 5-day change ending at day t (days -4..0)
res=[]
for a in A:
    i=idx.searchsorted(a)
    if i>=len(idx) or i<6 or (idx[i]-a).days>3: continue
    res.append(dict(d=a,pre=ch5.iloc[i]))
R=pd.DataFrame(res); base=ch5.mean()
L=['# 30y auction concession 1979-2001 (DGS30, bp over days -4..0)','',f'{len(R)} auctions with yield data; average 5-day change on all days {base:+.2f} bp.','',
 '| period | n | pre-auction 5d yield change bp | minus all-days avg | t |','|---|---|---|---|---|']
for a,b in [(1979,1989),(1990,2001),(1979,2001)]:
    s=R[(R.d.dt.year>=a)&(R.d.dt.year<=b)].pre; bb=ch5.loc[str(a):str(b)].mean()
    L.append(f'| {a}-{b} | {len(s)} | {s.mean():+.2f} | {s.mean()-bb:+.2f} | {(s.mean()-bb)/s.std()*np.sqrt(len(s)):.2f} |')
open('research/mission/m3_auct_1979.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
