"""auct (pre-30y-auction TLT short) by bond implied vol (VXTLT) at entry (13 Dec 2026, run G). Window = close of trading day -5
-> close of the auction day (live). Short P&L = -TLT return. Split by VXTLT vs its 1-year median."""
import io, numpy as np, pandas as pd, yfinance as yf, requests
v=pd.read_csv(io.StringIO(requests.get("https://cdn.cboe.com/api/global/us_indices/daily_prices/VXTLT_History.csv",timeout=30).text))
vx=pd.Series(v.iloc[:,-1].values,index=pd.to_datetime(v.iloc[:,0])).sort_index()
px=yf.download('TLT',start='2004-01-01',auto_adjust=True,progress=False)['Close'].squeeze(); idx=px.index
A=pd.to_datetime(pd.read_csv('research/mission/auction_dates_30y.csv').date); rows=[]
for a in A:
    i=idx.searchsorted(a)
    if i>=len(idx) or idx[i]!=a or i<6: continue
    e=idx[i-5]
    if e not in vx.index: continue
    rows.append(dict(d=a,r=-(px.iloc[i]/px.iloc[i-5]-1),rel=vx[e]/vx.loc[:e].tail(252).median()))
D=pd.DataFrame(rows)
out=['# auct window by TLT implied vol (VXTLT) at entry (13 Dec 2026, run G)\n','Short-TLT return over day -5 close -> auction-day close, bp.\n','| half | n high-vol | high bp | n low-vol | low bp | diff | t |','|---|---|---|---|---|---|---|']
for lo,hi in [('2006','2015'),('2016','2026')]:
    s=D[(D.d>=lo)&(D.d<=hi+'-12-31')]; a=s[s.rel>1].r; b=s[s.rel<=1].r
    t=(a.mean()-b.mean())/np.sqrt(a.var()/len(a)+b.var()/len(b))
    out.append(f'| {lo}-{hi} | {len(a)} | {a.mean()*1e4:+.1f} | {len(b)} | {b.mean()*1e4:+.1f} | {(a.mean()-b.mean())*1e4:+.1f} | {t:+.2f} |')
open('research/mission/m3_auct_bondvol.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
