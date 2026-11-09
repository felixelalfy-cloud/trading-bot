# Path 5: swing v3 (+MA200) on QQQ vs 50/50 QQQ+SPY sleeves, costs incl. Also no-margin (cap 1) real-money candidate.
import yfinance as yf, pandas as pd, numpy as np
def load(t):
    x=yf.download(t,period='max',interval='1d',progress=False,auto_adjust=True); x.columns=[c[0] for c in x.columns]; return x
Q,S=load('QQQ'),load('SPY')
def sleeve(q,cap,vt=0.20,cost=0.0003,margin=0.01,rf=0.02/252):
    r=q.Close.pct_change(); vol=r.rolling(20).std()*np.sqrt(252); ibs=(q.Close-q.Low)/(q.High-q.Low)
    on=np.zeros(len(q),bool); st=False
    for i in range(1,len(q)):
        if st and q.Close.iloc[i]>q.High.iloc[i-1]: st=False
        elif not st and ibs.iloc[i]<0.1: st=True
        on[i]=st
    on=pd.Series(on,index=q.index); ma=q.Close.rolling(200).mean()
    core=(vt/vol).clip(upper=1.0).where(q.Close>ma,0.0)
    w=(core+on.astype(float)).clip(upper=cap).shift(1).fillna(0)
    lev=(w-1).clip(lower=0); cash=(1-w).clip(lower=0)
    return (w*r+cash*rf-lev*(rf+margin/252)-cost*w.diff().abs().fillna(0)).fillna(0)
def m(x,name):
    x=x[x.index>='2000-01-01'].dropna(); eq=(1+x).cumprod(); dd=(eq/eq.cummax()-1).min()
    h=lambda a,b: x[(x.index>=a)&(x.index<b)]
    sh=lambda y: y.mean()/y.std()*np.sqrt(252)
    print(f'{name:34s} CAGR {100*(eq.iloc[-1]**(252/len(x))-1):5.1f}% Sharpe {sh(x):.2f} maxDD {100*dd:6.1f}% | Sharpe 2000-12 {sh(h("2000","2013")):.2f} 2013-26 {sh(h("2013","2027")):.2f} | last 1y {100*((1+h(str(x.index[-1]-pd.Timedelta(days=365))[:10],"2027")).prod()-1):5.1f}%')
rq=Q.Close.pct_change().fillna(0); rs=S.Close.pct_change().fillna(0)
m(rq,'B&H QQQ'); m(rs,'B&H SPY')
for cap in [2.0,1.0]:
    a=sleeve(Q,cap); b=sleeve(S,cap); ab=(0.5*a+0.5*b.reindex(a.index).fillna(0))
    m(a,f'swing QQQ cap{cap}'); m(b,f'swing SPY cap{cap}'); m(ab,f'50/50 QQQ+SPY cap{cap}')
