"""Short interest cross-section on the 346 live names (13 Dec 2026, run G). FINRA data 2018-26 (short_interest_finra.csv.gz).
At each month-end: latest SI known (settlement + 10 days). Long lowest days-to-cover quintile, short/compare highest; monthly, cost 0.05%/side on turnover."""
import json, pandas as pd, numpy as np, yfinance as yf
si=pd.read_csv('research/mission/short_interest_finra.csv.gz',parse_dates=['settlementDate'])
si['sym']=si.symbolCode.str.replace('.','-',regex=False); si['avail']=si.settlementDate+pd.Timedelta(days=10); si=si.sort_values('settlementDate')
names=sorted(si.sym.unique())
px=yf.download(names+['SPY'],start='2018-01-01',progress=False,auto_adjust=True)['Close']
m=px.resample('ME').last(); r=m.pct_change().shift(-1)  # next-month return
out=['# Short-interest cross-section, 346 large caps, FINRA 2018-26 (13 Dec 2026, run G)\n','Quintiles by days-to-cover (and by 1-month SI % change) known at month-end; next-month return; EW = all names. Cost 0.05%/side on turnover.\n','| signal | period | Q1 low - EW %/yr (t) | Q5 high - EW %/yr (t) | Q1-Q5 %/yr (t) |','|---|---|---|---|---|']
res={}
for var in ['daysToCoverQuantity','changePercent']:
    rows=[]
    for dt in m.index[1:-1]:
        k=si[si.avail<=dt].groupby('sym').tail(1).set_index('sym')
        k=k[k.avail>dt-pd.Timedelta(days=40)][var].dropna()
        rr=r.loc[dt].reindex(k.index).dropna(); k=k.reindex(rr.index)
        if len(k)<100: continue
        q=pd.qcut(k.rank(method='first'),5,labels=False)
        rows.append(dict(dt=dt,ew=rr.mean(),q1=rr[q==0].mean(),q5=rr[q==4].mean(),s1=set(rr[q==0].index),s5=set(rr[q==4].index)))
    df=pd.DataFrame(rows).set_index('dt')
    to1=[1.0]+[1-len(a&b)/max(len(a),1) for a,b in zip(df.s1[:-1],df.s1[1:])]
    to5=[1.0]+[1-len(a&b)/max(len(a),1) for a,b in zip(df.s5[:-1],df.s5[1:])]
    df['l']=df.q1-df.ew-np.array(to1)*0.001; df['h']=df.q5-df.ew-np.array(to5)*0.001; df['ls']=df.q1-df.q5-(np.array(to1)+np.array(to5))*0.001
    for lo,hi in [('2018','2022-06'),('2022-07','2026')]:
        p=df[lo:hi]; f=lambda s: f'{s.mean()*1200:+.1f} ({s.mean()/s.std()*np.sqrt(len(s)):+.2f})'
        out.append(f'| {var} | {lo}..{hi} | {f(p.l)} | {f(p.h)} | {f(p.ls)} |')
open('research/mission/m3_short_interest_xs.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
