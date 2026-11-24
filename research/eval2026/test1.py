exec(open('setups.py').read())
import itertools
def run(fn,**kw):
    out=[]
    for g in days:
        dd=g.d.iat[0]
        s=fn(g,**kw) if fn is orb else fn(g,avgrng=avg10.get(dd),**kw)
        if s: s['d']=dd; out.append(s)
    return pd.DataFrame(out)
def rep(df,nm):
    df['y']=pd.to_datetime(df.d).dt.year
    a=df[df.y<=2020]; b_=df[df.y>=2021]
    f=lambda x: f"n={len(x):4d} avgR {x.r.mean():+.3f} win {100*(x.r>0).mean():.0f}%"
    print(f"{nm:34s} IS15-20 {f(a)} | OOS21-25 {f(b_)}")
for m in (15,30,60):
    for sm in ('mid','opp'):
        for R in (1.0,1.5,2.0,3.0):
            rep(run(orb,mins=m,stopmode=sm,R=R),f"ORB{m} {sm} R{R}")
for at in ('10:30','11:00','12:00'):
    for R in (2.0,3.0):
        for sk in (0.15,0.25,0.4):
            rep(run(trend,at=at,R=R,stopk=sk),f"TREND {at} R{R} k{sk}")
