import pandas as pd
r=pd.read_pickle("bt.pkl"); days=sorted(r.day.unique()); mid=days[len(days)//2]
r["half"]=["A" if d<mid else "B" for d in r.day]
def f(df,h):
    s=df[df.half==h]; return f"{s.R.mean():+.3f}(n{len(s)})" if len(s) else "  n/a "
def rep(df,label): print(f"{label:38s} n={len(df):4d} avg={df.R.mean():+.3f} tot={df.R.sum():+6.1f} A:{f(df,'A')} B:{f(df,'B')} /day={len(df)/len(days):.1f}")
print("days",len(days),"split",mid)
for setup in ("weak_S","strong_L"):
  for k in (0.5,1.0):
    for mode in ("fix2","bot"):
        s=r[(r.setup==setup)&(r.k==k)&(r["mode"]==mode)]
        rep(s,f"{setup} k{k} {mode} all")
        rep(s[s.mkt_agree],f"{setup} k{k} {mode} +agree")
        rep(s[s.dec!="0952"],f"{setup} k{k} {mode} no0952")
        rep(s[(s.mkt_agree)&(s.dec!="0952")],f"{setup} k{k} {mode} agree+no0952")
