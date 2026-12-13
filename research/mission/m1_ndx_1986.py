"""Deeper check of the live MRD rule on the Nasdaq-100 INDEX 1986-1998 (before QQQ existed; never used).
Live rule: IBS<0.3 OR (RSI2<20 AND close>SMA200), long next day, cost 0.03%/side per signal day (conservative).
Also ^SOX (SMH twin) from 1994. Index levels (no dividends; NDX yield was tiny)."""
import yfinance as yf, numpy as np, pandas as pd
out=['# MRD live rule on ^NDX 1986-1998 and ^SOX 1994-1998 (unseen)','','| index | period | MRD CAGR | Sharpe | t | maxDD | expo % | B&H CAGR | B&H Sharpe | B&H maxDD |','|---|---|---|---|---|---|---|---|---|---|']
def rsi2(c):
    d=c.diff(); au=d.clip(lower=0).ewm(alpha=.5,adjust=False).mean(); ad=(-d.clip(upper=0)).ewm(alpha=.5,adjust=False).mean(); return 100-100/(1+au/ad)
def st(r):
    r=r.dropna(); eq=(1+r).cumprod(); return ((eq.iloc[-1])**(252/len(r))-1)*100, r.mean()/r.std()*np.sqrt(252), r.mean()/r.std()*np.sqrt(len(r)), (eq/eq.cummax()-1).min()*100
for s,per in [('^NDX',[('1986','1992'),('1993','1998'),('1986','1998')]),('^SOX',[('1995','1998')])]:
    d=yf.download(s,start='1985-01-01',end='1999-01-01',progress=False,auto_adjust=False); d.columns=d.columns.droplevel(1)
    c,h,l=d.Close,d.High,d.Low; ibs=(c-l)/(h-l).replace(0,np.nan)
    on=(ibs<0.3)|((rsi2(c)<20)&(c>c.rolling(200).mean()))
    nxt=c.pct_change().shift(-1); r=(nxt-0.0006).where(on,0.0); bh=c.pct_change()
    for a,b in per:
        m=st(r.loc[a:b]); B=st(bh.loc[a:b]); e=on.loc[a:b].mean()*100
        out.append(f'| {s} | {a}-{b} | {m[0]:.1f} | {m[1]:.2f} | {m[2]:.2f} | {m[3]:.0f} | {e:.0f} | {B[0]:.1f} | {B[1]:.2f} | {B[3]:.0f} |')
open('research/mission/m1_ndx_1986.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
