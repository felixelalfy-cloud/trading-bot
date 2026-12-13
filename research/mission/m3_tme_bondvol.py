"""tme (Treasury month-end) by bond volatility at entry (13 Dec 2026, run G). NEW data: Cboe VXTLT (TLT implied vol) via
cdn.cboe.com. Window = TLT close of the 4th-last trading day -> close of the last trading day (live entry/exit).
Question: bigger month-end edge when bond vol is high? (size tilt only if true in both halves)."""
import io, numpy as np, pandas as pd, yfinance as yf, requests
t=requests.get("https://cdn.cboe.com/api/global/us_indices/daily_prices/VXTLT_History.csv",timeout=30).text
v=pd.read_csv(io.StringIO(t)); v.columns=[c.upper() for c in v.columns]
vx=pd.Series(v.iloc[:,-1].values,index=pd.to_datetime(v['DATE'])).sort_index()
px=yf.download('TLT',start='2004-01-01',auto_adjust=True,progress=False)['Close'].squeeze()
idx=px.index; rows=[]
for m,g in pd.Series(idx,index=idx).groupby(idx.to_period('M')):
    d=list(g.index)
    if len(d)<6: continue
    e,x=d[-4],d[-1]
    if e not in vx.index: continue
    rows.append(dict(d=e,r=px[x]/px[e]-1,v=vx[e],v1y=vx.loc[:e].tail(252).median()))
D=pd.DataFrame(rows); D['rel']=D.v/D.v1y
out=['# tme window by TLT implied vol (VXTLT) at entry (13 Dec 2026, run G)\n','TLT return over the live tme window (entry close of the 4th-last day -> last day close), bp. Split by VXTLT vs its 1-year median.\n','| half | n high-vol | high bp | n low-vol | low bp | diff | t |','|---|---|---|---|---|---|---|']
for lo,hi in [('2008','2016'),('2017','2026')]:
    s=D[(D.d>=lo)&(D.d<=hi+'-12-31')]; a=s[s.rel>1].r; b=s[s.rel<=1].r
    t=(a.mean()-b.mean())/np.sqrt(a.var()/len(a)+b.var()/len(b))
    out.append(f'| {lo}-{hi} | {len(a)} | {a.mean()*1e4:+.1f} | {len(b)} | {b.mean()*1e4:+.1f} | {(a.mean()-b.mean())*1e4:+.1f} | {t:+.2f} |')
open('research/mission/m3_tme_bondvol.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out)); print(D.d.min())
