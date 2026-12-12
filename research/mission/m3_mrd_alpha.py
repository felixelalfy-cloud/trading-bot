"""Is MRD more than QQQ beta? Regress daily MRD returns on QQQ returns, unseen 2005-2015 and 2016-2026.
Also a beta-matched comparison: hold QQQ at MRD's average exposure every day."""
import numpy as np, pandas as pd, sys
px = pd.read_pickle(sys.argv[1] if len(sys.argv) > 1 else '/tmp/px.pkl'); C,H,L = px['Close'],px['High'],px['Low']
def rsi2(c):
    d=c.diff(); au=d.clip(lower=0).ewm(alpha=.5,adjust=False).mean(); ad=(-d.clip(upper=0)).ewm(alpha=.5,adjust=False).mean(); return 100-100/(1+au/ad)
def leg(s,cost=0.0003):
    c,h,l=C[s],H[s],L[s]; ibs=(c-l)/(h-l).replace(0,np.nan)
    on=((ibs<.3)|((rsi2(c)<20)&(c>c.rolling(200).mean()))).astype(float)
    return on*c.pct_change().shift(-1)-on.diff().abs().fillna(on)*cost, on
legs=[leg(s) for s in ['QQQ','SMH','XLK']]
r=pd.concat([x[0] for x in legs],axis=1).mean(axis=1); expo=pd.concat([x[1] for x in legs],axis=1).mean(axis=1)
q=C['QQQ'].pct_change().shift(-1)
out=[]
for a,b in [('2005','2015'),('2016','2026')]:
    y=r.loc[a:b].dropna(); x=q.loc[y.index].fillna(0)
    X=np.column_stack([np.ones(len(x)),x]); beta,res=np.linalg.lstsq(X,y,rcond=None)[0:2]
    e=y-X@beta; se=np.sqrt((e@e)/(len(y)-2)*np.linalg.inv(X.T@X).diagonal())
    match=q.loc[y.index]*expo.loc[a:b].mean()
    sh=lambda z: z.mean()/z.std()*np.sqrt(252); cg=lambda z:((1+z).prod()**(252/len(z))-1)*100
    out.append(dict(period=f'{a}-{b}',beta=round(beta[1],2),alpha_pct_yr=round(beta[0]*252*100,1),alpha_t=round(beta[0]/se[0],2),
      mrd_cagr=round(cg(y),1),mrd_sharpe=round(sh(y),2),qqq_same_expo_cagr=round(cg(match),1),qqq_same_expo_sharpe=round(sh(match),2)))
print(pd.DataFrame(out).to_markdown(index=False))
