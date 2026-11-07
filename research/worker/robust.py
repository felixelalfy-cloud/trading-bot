import pandas as pd, numpy as np, sys
sys.path.insert(0,'/home/claude/work'); from trend import run
pd.set_option('display.width',200)
res=[]
for at in ['10:00','10:30','11:00']:
  for sk in [0.2,0.25,0.33]:
    for tgt in [2,3]:
      df=run(at=at,th=0.004,stopk=sk,tgtR=tgt)
      for lo,hi in [(0,1.3),(1.3,1.5),(1.5,9),(1.4,9),(1.6,9)]:
        s=df[(df.vr>=lo)&(df.vr<hi)]
        res.append(dict(at=at,sk=sk,tgt=tgt,band=f'{lo}-{hi}',n=len(s),R=s.R.mean(),h1=s[s.y<=2020].R.mean(),h2=s[s.y>2020].R.mean(),yrs=f"{(s.groupby('y').R.mean()>0).sum()}/{s.y.nunique()}"))
r=pd.DataFrame(res).round(3); print(r.to_string())
r.to_csv('/home/claude/work/robust.csv')
