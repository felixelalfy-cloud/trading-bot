"""ROT (TLT/IAU 6m momentum, monthly) months split by the held asset's implied vol vs its 1y median at the decision
(Cboe GVZ for gold, VXTLT for TLT; 13 Dec 2026, run G). Size tilt only if the split agrees in both halves."""
import io, numpy as np, pandas as pd, yfinance as yf, requests
def cb(n):
    v=pd.read_csv(io.StringIO(requests.get(f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{n}_History.csv",timeout=30).text))
    return pd.Series(pd.to_numeric(v.iloc[:,-1],errors='coerce').values,index=pd.to_datetime(v.iloc[:,0])).sort_index().dropna()
vol={'GLD':cb('GVZ'),'TLT':cb('VXTLT')}
px=yf.download(['TLT','GLD'],start='2007-06-01',auto_adjust=True,progress=False)['Close']
me=px.resample('ME').last().index; idx=px.index; rows=[]
dates=[idx[idx<=d][-1] for d in me if idx[idx<=d].size]
for d,nx in zip(dates[:-1],dates[1:]):
    i=idx.get_loc(d)
    if i<126: continue
    mom=px.iloc[i]/px.iloc[i-126]-1; m=mom[mom>0]
    if not len(m): continue
    a=m.idxmax(); v=vol[a]
    if d not in v.index: continue
    rows.append(dict(d=d,a=a,r=px[a].loc[nx]/px[a].loc[d]-1,rel=v[d]/v.loc[:d].tail(252).median()))
D=pd.DataFrame(rows)
out=['# ROT months by implied vol of the held asset (13 Dec 2026, run G)\n','Next-month return of the ROT pick (TLT or GLD), %. high = implied vol above its 1y median at the decision close.\n','| half | n high | high % | n low | low % | diff | t |','|---|---|---|---|---|---|---|']
for lo,hi in [('2008','2016'),('2017','2026')]:
    s=D[(D.d>=lo)&(D.d<=hi+'-12-31')]; a=s[s.rel>1].r; b=s[s.rel<=1].r
    t=(a.mean()-b.mean())/np.sqrt(a.var()/len(a)+b.var()/len(b))
    out.append(f'| {lo}-{hi} | {len(a)} | {a.mean()*100:+.2f} | {len(b)} | {b.mean()*100:+.2f} | {(a.mean()-b.mean())*100:+.2f} | {t:+.2f} |')
open('research/mission/m3_rot_vol.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
