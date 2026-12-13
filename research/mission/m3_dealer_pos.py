"""Primary-dealer Treasury positions (NY Fed weekly, markets.newyorkfed.org/api/pd, free) vs bond returns (13 Dec 2026, run G).
Signal: change of dealer net position over 4 weeks (z-scored on trailing 52 weeks), known asofdate (Wed) + 8 days (Thu release).
Trade: next 5 trading days of TLT / IEF from the close after release; compare top vs bottom tercile; halves 2013-19 / 2020-26."""
import json, numpy as np, pandas as pd, yfinance as yf
px=yf.download(['TLT','IEF'],start='2013-01-01',progress=False,auto_adjust=True)['Close']
out=['# Primary-dealer Treasury positions vs next-week bond returns (13 Dec 2026, run G)\n','NY Fed weekly dealer net positions; 4-week change z-scored on 52 weeks; entry at the close 9 days after the as-of Wednesday (release Thu + 1), hold 5 days. bp = mean 5-day return.\n','| series | asset | half | n | low-z bp | high-z bp | high-low bp | t |','|---|---|---|---|---|---|---|---|']
for key in ['PDPOSGST-TOT','PDPOSGSC-G7L11']:
    d=pd.DataFrame(json.load(open(f'research/mission/nyfed_pd_{key}.json'))['pd']['timeseries'])
    s=pd.Series(pd.to_numeric(d.value,errors='coerce').values,index=pd.to_datetime(d.asofdate)).sort_index().dropna()
    ch=s.diff(4); z=(ch-ch.rolling(52).mean())/ch.rolling(52).std()
    for a in ['TLT','IEF']:
        p=px[a].dropna(); rows=[]
        for dt,v in z.dropna().items():
            e=p.index.searchsorted(dt+pd.Timedelta(days=9))
            if e+5>=len(p): continue
            rows.append((p.index[e],v,p.iloc[e+5]/p.iloc[e]-1))
        df=pd.DataFrame(rows,columns=['d','z','r']).set_index('d')
        for lo,hi in [('2013','2019'),('2020','2026')]:
            q=df[lo:hi]; lo_=q[q.z<q.z.quantile(1/3)].r; hi_=q[q.z>q.z.quantile(2/3)].r
            diff=hi_.mean()-lo_.mean(); se=np.sqrt(hi_.var()/len(hi_)+lo_.var()/len(lo_))
            out.append(f'| {key} | {a} | {lo}-{hi} | {len(q)} | {lo_.mean()*1e4:+.1f} | {hi_.mean()*1e4:+.1f} | {diff*1e4:+.1f} | {diff/se:+.2f} |')
open('research/mission/m3_dealer_pos.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
