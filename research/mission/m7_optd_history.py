"""IBKR option D on unseen 1975-2004 (proxy): does the rotation half help? Monthly.
Equity = Ken French US market (daily for 21d vol). Vol target scaled to 10% (market vol ~2/3 of Nasdaq vol, live uses 15% on QQQ).
Rotation = better of synthetic 10y Treasury (FRED DGS10) / gold (monthly averages, signal lagged 1 extra month = calibrated) by 6m
return if > 0, else cash. Variants: D = 50% vol-managed equity + 50% rotation (live rule); D_noROT = 50% vol-managed + 50% cash;
VM100 = 100% vol-managed equity (rest cash); MKT = buy & hold. No costs (monthly, few tickets)."""
import pandas as pd, numpy as np, io
E='/tmp/claude-0/ext/'
def ffread(f,fmt):
    t=open(E+f).read().split('\n'); s=[i for i,l in enumerate(t) if l.startswith(',')][0]; L=[t[s]]
    for l in t[s+1:]:
        k=l.split(',')[0].strip()
        if k.isdigit() and len(k)==len(fmt.replace('%Y','2000').replace('%m','01').replace('%d','01')): L.append(l)
        elif len(L)>1: break
    d=pd.read_csv(io.StringIO('\n'.join(L)),index_col=0)/100; d.index=pd.to_datetime(d.index.astype(str),format=fmt); return d
fd=ffread('F-F_Research_Data_Factors_daily.csv','%Y%m%d'); mkt_d=fd['Mkt-RF']+fd.RF
vol=(mkt_d.rolling(21).std()*np.sqrt(252)).resample('ME').last()
fm=ffread('F-F_Research_Data_Factors.csv','%Y%m'); fm.index=fm.index+pd.offsets.MonthEnd(0)
mkt=fm['Mkt-RF']+fm.RF; rf=fm.RF
y=pd.read_csv('research/mission/fred_DGS10.csv',index_col=0,parse_dates=True).iloc[:,0].apply(pd.to_numeric,errors='coerce').dropna()/100
ym=y.resample('ME').last(); dy=ym.diff(); D=(1-(1+ym.shift(1)/2)**(-20))/ym.shift(1); bond=ym.shift(1)/12-D*dy+0.5*D**2*dy**2
g=pd.read_csv(E+'gold_monthly.csv'); g.index=pd.to_datetime(g.Date)+pd.offsets.MonthEnd(0); gold=g.Price.pct_change()
df=pd.DataFrame(dict(mkt=mkt,rf=rf,bond=bond,gold=gold,vol=vol)).dropna()
m6=(1+df[['bond','gold']]).rolling(6).apply(np.prod,raw=True)-1; sig=m6.shift(2).dropna(); df=df.loc[sig.index]  # decided at t-1 with one extra month lag
rotr=pd.Series(np.where(sig.max(axis=1)>0,np.where(sig.idxmax(axis=1).eq('bond'),df.bond,df.gold),df.rf),index=df.index)
q=(0.10/df.vol.shift(1)).clip(upper=1)
vm=q*df.mkt+(1-q)*df.rf
V=dict(D=0.5*vm+0.5*rotr, D_noROT=0.5*vm+0.5*df.rf, VM100=vm, MKT=df.mkt)
def st(x,r):
    ex=x-r; eq=(1+x).cumprod()
    return f'{((1+x).prod()**(12/len(x))-1)*100:.1f} / {ex.mean()/ex.std()*np.sqrt(12):.2f} / {(eq/eq.cummax()-1).min()*100:.0f}'
L=['# Option D on unseen history (proxy): CAGR % / Sharpe / maxDD %','','| period | '+' | '.join(V)+' |','|---|'+'---|'*len(V)]
for a,b in [('1975','1989'),('1990','2004'),('2005','2026')]:
    s=sig.loc[a:b].dropna().index
    L.append(f'| {a}-{b} | '+' | '.join(st(v.loc[s],df.rf.loc[s]) for v in V.values())+' |')
open('research/mission/m7_optd_history.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
