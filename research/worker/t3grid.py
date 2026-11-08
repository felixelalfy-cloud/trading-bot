import pandas as pd, numpy as np
D=pd.read_parquet('/home/claude/data/daily.parquet'); D=D[D.index>=D.index[60]]
cost=1.5/D.c
def stats(r):
    r=r.dropna(); r=r[r!=0]; y=r.groupby(r.index.year).mean()
    return len(r),1e4*r.mean(),r.mean()/r.std()*np.sqrt(len(r)),(y>0).sum(),len(y),1e4*r[r.index.year<=2020].mean(),1e4*r[r.index.year>2020].mean()
rows=[]
for at in ['1300','1330','1400','1430']:
  for th in [0.003,0.004,0.005,0.006,0.008,0.010]:
    for usevw in [True,False]:
      p=D['p'+at]; mv=p/D.o-1; vw=D.get('vw'+at, pd.Series(np.nan,index=D.index))
      if usevw and at in ('1330','1400'):
          s=np.where((mv>=th)&(p>vw),1,np.where((mv<=-th)&(p<vw),-1,0))
      elif usevw: continue
      else: s=np.where(mv>=th,1,np.where(mv<=-th,-1,0))
      r=pd.Series(s,index=D.index)*(D.p1559/p-1)-cost*(s!=0)
      n,m,t,yp,ny,a,b=stats(r); rows.append((at,th,usevw,n,round(m,2),round(t,2),f'{yp}/{ny}',round(a,2),round(b,2)))
print(pd.DataFrame(rows,columns=['at','th','vwap','n','bp','t','yrs+','15-20','21-25']).to_string())
