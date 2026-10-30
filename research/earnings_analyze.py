import pandas as pd, numpy as np
df = pd.read_csv("research/earnings_dataset.csv")
df["period"] = np.where(df.react_day < "2023-07-01", "2020-23", "2023-26")
def grp(name, m, side=1):
    out=[]
    for per, g in [("ALL", df[m])] + [(p, df[m & (df.period==p)]) for p in ["2020-23","2023-26"]]:
        if len(g)==0: out.append(f"{per}: -"); continue
        d5, d20 = side*g.drift5, side*g.drift20
        out.append(f"{per}: n={len(g):3d}  5d {d5.mean():+.2f}% (win {np.mean(d5>0)*100:.0f}%)  20d {d20.mean():+.2f}% (win {np.mean(d20>0)*100:.0f}%)")
    print(f"\n## {name}\n  " + "\n  ".join(out))
print("Entry = close of reaction day. Returns = stock minus SPY. side=-1 means short.")
grp("Everyone (baseline)", df.gap.notna())
grp("Gap UP >3% and HELD (close > open) -> LONG", (df.gap>3)&df.held)
grp("Gap UP >3% but FADED (close < open) -> LONG", (df.gap>3)&~df.held)
grp("Gap DOWN < -3% and kept falling -> SHORT", (df.gap<-3)&~df.held, -1)
grp("Gap DOWN < -3% but bounced -> LONG", (df.gap<-3)&df.held)
grp("Big beat (surprise >10%) + gap up -> LONG", (df.surprise>10)&(df.gap>0))
grp("Miss (surprise <0) + gap down -> SHORT", (df.surprise<0)&(df.gap<0), -1)
grp("Big move day1 > +8% -> LONG", df.day1>8)
grp("Big drop day1 < -8% -> LONG (rebound?)", df.day1<-8)
