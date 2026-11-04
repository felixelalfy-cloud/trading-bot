import pandas as pd, numpy as np
b=pd.read_pickle("base60.pkl"); r=pd.read_pickle("setups60.pkl")
g=r[["t","day","gap","news"]].drop_duplicates(["t","day"])
b=b.merge(g,on=["t","day"],how="left")
days=sorted(b.day.unique()); mid=days[len(days)//2]
def show(lab,x):
    if len(x)<5: print(lab,"n",len(x)); return
    t=x.R.mean()/x.R.std()*np.sqrt(len(x))
    print(f"{lab:52} n={len(x):4} {x.R.mean():+.3f}R win {np.mean(x.R>0)*100:3.0f}% t {t:+.2f} | halves {x[x.day<mid].R.mean():+.2f} {x[x.day>=mid].R.mean():+.2f} | days w/ trade {x.day.nunique()}")
S=b[(b.side==-1)&(~b.vw)]
pool=S[S.rs<=-3]
show("short rs<=-3 below VWAP (all)",pool)
show("  ...with |gap|>=3 (news/earnings)",pool[pool.gap.abs()>=3])
show("  ...no big gap",pool[pool.gap.abs()<3])
show("  ...gap DOWN >=3",pool[pool.gap<=-3])
cap2=pool.sort_values("rs").groupby("day").head(2); show("max 2/day (weakest first)",cap2)
cap1=pool.sort_values("rs").groupby("day").head(1); show("max 1/day",cap1)
# must-trade: if no rs<=-3 stock, take weakest below VWAP with rs<=-2
fb=S[S.rs<=-2].sort_values("rs").groupby("day").head(1); miss=set(days)-set(cap2.day)
show("fallback days only (rs -2..-3, 1 trade)",fb[fb.day.isin(miss)&(fb.rs>-3)])
must=pd.concat([cap2,fb[fb.day.isin(miss)]]); show("MUST-TRADE rule (cap2 + fallback)",must)
# equity in $ at $300 risk
pnl=must.groupby("day").R.sum()*300
print(f"MUST-TRADE at $300 risk: total ${pnl.sum():+,.0f}, days {len(pnl)}, win days {np.mean(pnl>0)*100:.0f}%, worst day ${pnl.min():+,.0f}, maxDD ${ (pnl.cumsum()-pnl.cumsum().cummax()).min():+,.0f}")
print("\n3 NOV 2026 candidates (11:52 short, rs<=-2 below VWAP):")
y=S[(S.day==pd.Timestamp('2026-11-03').date())&(S.rs<=-2)].sort_values("rs")
print(y[["t","rs","gap","R"]].round(2).to_string(index=False))
