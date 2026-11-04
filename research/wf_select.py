import pandas as pd, numpy as np
r=pd.read_pickle("wf_rows.pkl"); days=sorted(r.day.unique())
idx={d:i for i,d in enumerate(days)}; r["i"]=r.day.map(idx)
setups=r.setup.unique()
out={}
for W in (20,40,60,120):
    chosen=[]; picks=[]
    for i in range(W,len(days)):
        past=r[(r.i>=i-W)&(r.i<i)]
        m=past.groupby("setup").R.agg(["mean","count"]); m=m[m["count"]>=20]
        if m.empty: continue
        best=m["mean"].idxmax(); picks.append(best)
        today=r[(r.i==i)&(r.setup==best)].sort_values("score",ascending=False).head(1)
        chosen.append(today)
    c=pd.concat(chosen); c=c.sort_values("day")
    h=len(c)//2
    out[W]=(len(c),c.R.mean(),c.R.mean()/c.R.std()*np.sqrt(len(c)),c.iloc[:h].R.mean(),c.iloc[h:].R.mean(),pd.Series(picks).value_counts().head(3).to_dict())
# benchmark: random setup each day / all setups average / fixed gapfade_S top1
allavg=r.groupby("setup").R.mean().mean()
fx=r[r.setup=="gapfade_S"].sort_values("score",ascending=False).groupby("day").head(1)
print(f"benchmark: average setup {allavg:+.3f}R | fixed best-in-hindsight gapfade_S top1/day {fx.R.mean():+.3f}R n={len(fx)}")
for W,(n,m,t,a,b,p) in out.items():
    print(f"pick best setup of last {W:3} days -> trade its top-1: n={n} {m:+.3f}R t {t:+.2f} | halves {a:+.3f} {b:+.3f} | most picked {p}")
