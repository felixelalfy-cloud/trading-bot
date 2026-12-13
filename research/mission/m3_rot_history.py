"""Deeper check of the live ROT sleeve (better of long Treasury / gold by 6m return if > 0, else cash; monthly)
on UNSEEN history 1975-2004 (ROT was found on 2005-26). Data: FRED DGS10 -> synthetic 10y par-bond total return
(IEF-like; IEF/GLD gave the same result as TLT/GLD 2005-26), gold monthly AVERAGE prices (github datasets/gold-prices),
Ken French market + RF. Calibration: the same averaged-data method on 2005-26 vs the real ETF result.
Gold averages smooth returns -> also a 'skip-1' variant (signal one month older) to kill smoothing leakage."""
import pandas as pd, numpy as np, io, sys
E='/tmp/claude-0/ext/'
y=pd.read_csv('research/mission/fred_DGS10.csv',index_col=0,parse_dates=True).iloc[:,0].apply(pd.to_numeric,errors='coerce').dropna()/100
ym=y.resample('ME').last()
def dur(r,n=10): return (1-(1+r/2)**(-2*n))/r
dy=ym.diff(); D=dur(ym.shift(1)); bond=ym.shift(1)/12-D*dy+0.5*D**2*dy**2
g=pd.read_csv(E+'gold_monthly.csv'); g.index=pd.to_datetime(g.Date)+pd.offsets.MonthEnd(0); gold=g.Price.pct_change()
t=open(E+'F-F_Research_Data_Factors.csv').read().split('\n'); s=[i for i,l in enumerate(t) if l.startswith(',')][0]
lines=[t[s]]; 
for l in t[s+1:]:
    if l[:6].strip().isdigit() and len(l.split(',')[0].strip())==6: lines.append(l)
    elif lines[1:] : break
ff=pd.read_csv(io.StringIO('\n'.join(lines)),index_col=0)/100; ff.index=pd.to_datetime(ff.index.astype(str),format='%Y%m')+pd.offsets.MonthEnd(0)
df=pd.DataFrame(dict(bond=bond,gold=gold,mkt=ff['Mkt-RF']+ff.RF,rf=ff.RF)).dropna()
def rot(df,skip=0,lb=6):
    m6=(1+df[['bond','gold']]).rolling(lb).apply(np.prod,raw=True)-1
    sig=m6.shift(1+skip).dropna(); df=df.loc[sig.index]
    best=sig.idxmax(axis=1); pos=sig.max(axis=1)>0
    r=np.where(pos, np.where(best=='bond',df.bond,df.gold), df.rf)
    return pd.Series(r,index=df.index)
def st(x,rf):
    ex=x-rf.reindex(x.index); sh=ex.mean()/ex.std()*np.sqrt(12); tt=ex.mean()/ex.std()*np.sqrt(len(ex))
    eq=(1+x).cumprod(); return (1+x).prod()**(12/len(x))-1, sh, tt, (eq/eq.cummax()-1).min()
L=['# ROT on unseen history 1975-2004 (synthetic 10y bond + gold monthly averages)','',
 '| variant | period | ROT CAGR | ROT Sharpe | t | maxDD | corr w/ market | market Sharpe | 50/50 mkt+ROT Sharpe | gain |','|---|---|---|---|---|---|---|---|---|---|']
for skip in (0,1):
    r=rot(df,skip)
    for a,b in [('1975','1989'),('1990','2004'),('1975','2004'),('2005','2026')]:
        x=r.loc[a:b]; d=df.loc[x.index]
        c,sh,tt,dd=st(x,d.rf); _,msh,_,_=st(d.mkt,d.rf); _,csh,_,_=st(0.5*x+0.5*d.mkt,d.rf)
        L.append(f'| skip{skip} | {a}-{b} | {c*100:.1f} | {sh:.2f} | {tt:.2f} | {dd*100:.0f} | {x.corr(d.mkt):.2f} | {msh:.2f} | {csh:.2f} | {csh-msh:+.2f} |')
# calibration with real ETFs 2005-26 (IEF/GLD month-end)
import yfinance as yf
p=yf.download(['IEF','GLD'],start='2004-06-01',auto_adjust=True,progress=False)['Close'].resample('ME').last().pct_change()
real=pd.DataFrame(dict(bond=p.IEF,gold=p.GLD)).join(df[['mkt','rf']]).dropna()
x=rot(real).loc['2005':'2026']; d=real.loc[x.index]; c,sh,tt,dd=st(x,d.rf); _,csh,_,_=st(0.5*x+0.5*d.mkt,d.rf); _,msh,_,_=st(d.mkt,d.rf)
L.append(f'| REAL IEF/GLD ETFs | 2005-2026 | {c*100:.1f} | {sh:.2f} | {tt:.2f} | {dd*100:.0f} | {x.corr(d.mkt):.2f} | {msh:.2f} | {csh:.2f} | {csh-msh:+.2f} |')
open('research/mission/m3_rot_history.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
