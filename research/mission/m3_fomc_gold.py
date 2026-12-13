"""FOMC days in gold / long Treasuries / dollar (not tested before: m3_fomc was equities, FOMC bonds weak). Return on the
day before + FOMC day (close -2 to close 0) vs average 2-day return. GLD, TLT, UUP. 2005-15 / 2016-26. 175 dates."""
import pandas as pd, numpy as np, yfinance as yf
F=pd.to_datetime(pd.read_csv('research/mission/fomc_dates.csv').date)
p=yf.download(['GLD','TLT','UUP'],start='2004-12-01',auto_adjust=True,progress=False)['Close']
r2=(p/p.shift(2)-1)*100
L=['# FOMC window (day -1 and 0) in GLD / TLT / UUP','','| sym | period | n | FOMC 2d % | all 2d % | diff | t |','|---|---|---|---|---|---|---|']
for s in ['GLD','TLT','UUP']:
    for a,b in [('2005','2015'),('2016','2026')]:
        x=r2[s].loc[a:b].dropna(); ev=x[x.index.isin(F)]
        t=(ev.mean()-x.mean())/(ev.std()/np.sqrt(len(ev)))
        L.append(f'| {s} | {a}-{b} | {len(ev)} | {ev.mean():+.3f} | {x.mean():+.3f} | {ev.mean()-x.mean():+.3f} | {t:.2f} |')
open('research/mission/m3_fomc_gold.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
