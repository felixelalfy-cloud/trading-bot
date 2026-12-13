"""MRD sizing by the short-end VIX curve (13 Dec 2026, run G). New data: Cboe VIX9D (2011+) via cdn.cboe.com.
MRD earns much of its money on panic days (m3_mrd_vix.md). Question: are MRD trades entered when VIX9D > VIX (short-end
inversion = acute fear) better per trade than the rest? If yes in both halves -> candidate size tilt (not a filter)."""
import sys, os, io, numpy as np, pandas as pd, yfinance as yf, requests
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs
def cboe(n):
    t=requests.get(f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{n}_History.csv",timeout=30).text
    d=pd.read_csv(io.StringIO(t)); d.columns=[c.upper() for c in d.columns]
    return pd.Series(d['CLOSE'].values,index=pd.to_datetime(d['DATE'])).sort_index()
v9=cboe('VIX9D'); vx=cboe('VIX'); ratio=(v9/vx).dropna()
px=yf.download(cs.MRD,start='2010-01-01',auto_adjust=True,progress=False)
C,H,L=px['Close'],px['High'],px['Low']
w=cs.weights(C.assign(TLT=C.QQQ,IAU=C.QQQ),H.assign(TLT=H.QQQ,IAU=H.QQQ),L.assign(TLT=L.QQQ,IAU=L.QQQ),start='2011-01-04')[cs.MRD]
R=C.pct_change().shift(-1)   # next-day return after an entry at the close
rows=[]
for s in cs.MRD:
    e=w[s]>0
    for d in w.index[e]:
        if d in ratio.index and pd.notna(R[s].get(d)): rows.append(dict(d=d,s=s,r=R[s][d]-2*cs.COST,inv=ratio[d]>1.0,ratio=ratio[d]))
D=pd.DataFrame(rows)
out=['# MRD trades by VIX9D/VIX at entry (13 Dec 2026, run G)\n','MRD entries (live rule, QQQ/SMH/XLK), next-day return after 0.06% round trip, bp. inv = VIX9D > VIX at the entry close.\n','| half | n inv | inv bp | n normal | normal bp | diff | t |','|---|---|---|---|---|---|---|']
for lo,hi in [('2011','2018'),('2019','2026')]:
    s=D[(D.d>=lo)&(D.d<=hi+'-12-31')]; a=s[s.inv].r; b=s[~s.inv].r
    t=(a.mean()-b.mean())/np.sqrt(a.var()/len(a)+b.var()/len(b))
    out.append(f'| {lo}-{hi} | {len(a)} | {a.mean()*1e4:+.1f} | {len(b)} | {b.mean()*1e4:+.1f} | {(a.mean()-b.mean())*1e4:+.1f} | {t:+.2f} |')
open('research/mission/m1_mrd_vix9d.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
