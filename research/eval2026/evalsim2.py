exec(open('setups.py').read())
T={};O={}
for g in days:
    dd=g.d.iat[0]; a=avg10.get(dd)
    t=trend(g,at='10:30',R=3.0,stopk=0.25,avgrng=a)
    if t: T[dd]=t
    o=orb(g,mins=15,stopmode='opp',R=3.0)
    if o: O[dd]=o
dates=[d for d in sorted({g.d.iat[0] for g in days}) if not pd.isna(avg10.get(d))]
COST=3.4
def window(ds,rt,ro,days_limit=21):
    bal=50000; hi=50000
    for d in ds[:days_limit]:
        line=hi-2000
        for src,risk in ((O,ro),(T,rt)):
            v=src.get(d)
            if v and risk:
                n=int(risk//(v['stop']*2))
                if n>=1: bal+=n*(v['r']*v['stop']*2-COST)
                if bal<=line: return 'fail'
        if bal>=53000: return 'pass'
        hi=max(hi,bal)
    return 'open'
def run(rt,ro,lo_year=2021,W=17):
    lo=dates.index(next(d for d in dates if d.year>=lo_year)); r={'pass':0,'fail':0,'open':0}
    for s in range(lo,len(dates)-W,3): r[window(dates[s:s+W],rt,ro,W)]+=1
    t=sum(r.values()); return {k:round(100*v/t) for k,v in r.items()}
for rt,ro in ((600,0),(450,0),(450,300),(400,400),(600,300),(300,300)):
    print(f"TREND ${rt} + ORB15 ${ro}  17 days 2021-25: {run(rt,ro)}   all years: {run(rt,ro,2015)}")
lo=dates.index(next(d for d in dates if d.year>=2021)); W=17; a=b=either=0; n=0
for s in range(lo,len(dates)-W,3):
    x=window(dates[s:s+W],600,0,W); y=window(dates[s:s+W],0,600,W); n+=1
    a+=x=='pass'; b+=y=='pass'; either+=(x=='pass' or y=='pass')
print("acc1 TREND600",round(100*a/n),"acc2 ORB15-600",round(100*b/n),"at least one passes",round(100*either/n))
