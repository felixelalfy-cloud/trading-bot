import pandas as pd, numpy as np
x=pd.read_pickle('/home/claude/data/nq_1h_yf.pkl'); x.columns=[c[0] for c in x.columns]
x.index=x.index.tz_convert('America/New_York'); r=x.between_time('09:30','15:30')
rows=[]
for d,g in r.groupby(r.index.date):
    t=list(g.index.strftime('%H:%M'))
    if not all(k in t for k in ['09:30','13:30','15:30']): continue
    o=g.Open.iloc[0]; pre=g.iloc[:t.index('13:30')]
    tp=(pre.High+pre.Low+pre.Close)/3; vw=(tp*pre.Volume).sum()/max(pre.Volume.sum(),1)
    p=g.Open.iloc[t.index('13:30')]; c=g.Close.iloc[t.index('15:30')]
    rows.append(dict(d=pd.Timestamp(d),o=o,p=p,vw=vw,c=c))
F=pd.DataFrame(rows).set_index('d')
for th in [0.004,0.005,0.006,0.008]:
    mv=F.p/F.o-1; s=np.where((mv>=th)&(F.p>F.vw),1,np.where((mv<=-th)&(F.p<F.vw),-1,0))
    rr=pd.Series(s,index=F.index)*(F.c/F.p-1)-1.5/F.c*(s!=0)
    for nm,msk in [('seen  (to 2025-07-24)',rr.index<='2025-07-24'),('FRESH (2025-07-25..)',rr.index>'2025-07-24')]:
        q=rr[msk]; q=q[q!=0]
        print(f'th {th} {nm}: n={len(q)} mean {1e4*q.mean():.2f}bp t={q.mean()/q.std()*np.sqrt(len(q)):.2f} win {100*(q>0).mean():.0f}%')
print(F.index.min(),F.index.max(),len(F))
