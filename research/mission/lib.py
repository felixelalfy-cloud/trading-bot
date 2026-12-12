import numpy as np, pandas as pd
def rsi2(c):
    d=c.diff(); au=d.clip(lower=0).ewm(alpha=.5,adjust=False).mean(); ad=(-d.clip(upper=0)).ewm(alpha=.5,adjust=False).mean(); return 100-100/(1+au/ad)
def stats(r):
    r=r.dropna(); n=len(r)
    if n<50 or r.std()==0: return dict(cagr=None,sharpe=None,maxdd=None,t=None)
    eq=(1+r).cumprod()
    return dict(cagr=round((eq.iloc[-1]**(252/n)-1)*100,1), sharpe=round(r.mean()/r.std()*252**.5,2),
                maxdd=round((eq/eq.cummax()-1).min()*100,1), t=round(r.mean()/r.std()*n**.5,2))
def alpha(r,q):
    y=r.dropna(); x=q.reindex(y.index).fillna(0); X=np.column_stack([np.ones(len(x)),x])
    b=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@b; se=np.sqrt((e@e)/(len(y)-2)*np.linalg.inv(X.T@X).diagonal())
    return dict(beta=round(b[1],2), alpha_yr=round(b[0]*252*100,1), alpha_t=round(b[0]/se[0],2))
