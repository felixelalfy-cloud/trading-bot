import pandas as pd
r=pd.read_pickle("bt.pkl"); days=sorted(r.day.unique()); mid=days[len(days)//2]
r["half"]=["A" if d<mid else "B" for d in r.day]
t1,t2=days[len(days)//3],days[2*len(days)//3]
r["third"]=[1 if d<t1 else (2 if d<t2 else 3) for d in r.day]
def f(df,h,col="half"):
    s=df[df[col]==h]; return f"{s.R.mean():+.3f}({len(s)})" if len(s) else " n/a "
def rep(df,label): print(f"{label:44s} n={len(df):4d} avg={df.R.mean():+.3f} win={(df.R>0).mean()*100:3.0f}% A:{f(df,'A')} B:{f(df,'B')} T:{f(df,1,'third')} {f(df,2,'third')} {f(df,3,'third')} /d={len(df)/len(days):.1f} nTick={df.t.nunique()}")
for setup in ("weak_S","strong_L","fade_S","buyweak_L"):
  for k in (0.5,1.0):
    for mode in ("fix2","bot"):
        s=r[(r.setup==setup)&(r.k==k)&(r["mode"]==mode)]
        for dec in ("0952","1152","1452"): rep(s[s.dec==dec],f"{setup} k{k} {mode} {dec}")
