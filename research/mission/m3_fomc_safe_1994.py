"""Unseen-period check of the 'fomc_safe' watch rule (m3_fomc_gold.md, found on 2005-26): 1994-2004 FOMC decision days
(federalreserve.gov fomchistorical pages, 89 meetings incl. multi-day). Bonds: DGS10 / DGS30 yield change from close -2 to close 0
(rule predicts a FALL), dollar: FRED DTWEXB broad index (1995+, predicts a FALL), gold: GC=F futures (2000+, predicts a RISE)."""
import pandas as pd, numpy as np, yfinance as yf
F=pd.to_datetime(pd.read_csv('research/mission/fomc_dates_1994_2004.csv').date)
def rd(p,col=None):
    s=pd.read_csv(p,index_col=0,parse_dates=True).iloc[:,0]; return pd.to_numeric(s,errors='coerce').dropna()
ser={'DGS10 (bp)':rd('research/mission/fred_DGS10.csv')*100,'DGS30 (bp)':rd('research/mission/fred_DGS30.csv')*100,
     'dollar DTWEXB (%)':np.log(rd('/tmp/claude-0/ext/dtwexb.csv'))*100}
g=yf.download('GC=F',start='2000-08-01',end='2005-01-31',progress=False,auto_adjust=True)['Close'].squeeze()
ser['gold GC=F (%)']=np.log(g)*100
L=['# fomc_safe on unseen 1994-2004','','| series | n | FOMC 2d change | all 2d change | diff | t | predicted sign |','|---|---|---|---|---|---|---|']
for k,s in ser.items():
    s=s.loc['1994':'2004']; c=s-s.shift(2); c=c.dropna(); ev=c[c.index.isin(F)]
    d=ev.mean()-c.mean(); t=d/(ev.std()/np.sqrt(len(ev)))
    pred='-' if ('DGS' in k or 'dollar' in k) else '+'
    L.append(f'| {k} | {len(ev)} | {ev.mean():+.3f} | {c.mean():+.3f} | {d:+.3f} | {t:.2f} | {pred} {"OK" if np.sign(d)==(1 if pred=="+" else -1) else "WRONG"} |')
open('research/mission/m3_fomc_safe_1994.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
