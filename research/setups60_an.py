import pandas as pd, numpy as np
r=pd.read_pickle("setups60.pkl"); days=sorted(r.day.unique()); mid=days[len(days)//2]
def st(x):
    n=len(x); 
    if n<5: return f"n={n}"
    t=x.mean()/x.std()*np.sqrt(n) if x.std()>0 else 0
    return f"n={n:4} {x.mean():+.3f}R win {np.mean(x>0)*100:3.0f}% t {t:+.2f}"
print("setup        side | target 2R                          | hold to 15:35                       | 1st half R | 2nd half R")
for (s,sd),g in r.groupby(["setup","side"]):
    a,b=g[g.day<mid],g[g.day>=mid]
    print(f"{s:12} {sd:+d}  | {st(g.R):35} | {st(g.R_hold):35} | {a.R.mean():+.2f} ({len(a)}) | {b.R.mean():+.2f} ({len(b)})")
print("\nper day count of candidates:", r.groupby("day").size().describe()[["mean","min","max"]].round(1).to_dict())
