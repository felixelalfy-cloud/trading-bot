import pandas as pd, numpy as np
b=pd.read_parquet('nq5_rth.parquet'); b['d']=b.index.date; b['t']=b.index.strftime('%H:%M')
days=[g for _,g in b.groupby('d') if len(g)>=70]
def sim(g,k,side,e,stop_pts,tgt_pts):
    """enter at open of bar k; returns R"""
    for i in range(k,len(g)):
        h,l=g.high.iat[i],g.low.iat[i]
        if side>0:
            if l<=e-stop_pts: return -1.0
            if h>=e+tgt_pts: return tgt_pts/stop_pts
        else:
            if h>=e+stop_pts: return -1.0
            if l<=e-tgt_pts: return tgt_pts/stop_pts
    return side*(g.close.iat[-1]-e)/stop_pts
def orb(g,mins=30,stopmode='mid',R=2.0,cutoff='12:00'):
    n=mins//5; rng=g.iloc[:n]; hi,lo=rng.high.max(),rng.low.min(); w=hi-lo
    if w<=0: return None
    for i in range(n,len(g)):
        if g.t.iat[i]>=cutoff: return None
        c=g.close.iat[i]
        if c>hi or c<lo:
            side=1 if c>hi else -1
            if i+1>=len(g): return None
            e=g.open.iat[i+1]
            stop=(e-(hi+lo)/2)*side if stopmode=='mid' else (e-(lo if side>0 else hi))*side
            if stop<=2: return None
            return dict(side=side,stop=stop,r=sim(g,i+1,side,e,stop,R*stop),t=g.t.iat[i])
    return None
def trend(g,at='11:00',R=3.0,stopk=0.25,avgrng=None):
    idx=np.where(g.t.values==at)[0]
    if not len(idx) or avgrng is None: return None
    k=idx[0]; o=g.open.iat[0]; px=g.close.iat[k-1]
    pv=(g.close*g.volume).iloc[:k].sum()/max(g.volume.iloc[:k].sum(),1)
    side=1 if (px>o and px>pv) else -1 if (px<o and px<pv) else 0
    if not side: return None
    e=g.open.iat[k]; stop=stopk*avgrng
    return dict(side=side,stop=stop,r=sim(g,k,side,e,stop,R*stop),t=at)
rngs=pd.Series({g.d.iat[0]:g.high.max()-g.low.min() for g in days}); avg10=rngs.rolling(10).mean().shift(1)
