exec(open('setups.py').read())
recs={}
for g in days:
    dd=g.d.iat[0]; a=avg10.get(dd)
    t=trend(g,at='10:30',R=3.0,stopk=0.25,avgrng=a)
    if t: recs[dd]=t
dates=sorted({g.d.iat[0] for g in days}); dates=[d for d in dates if not pd.isna(avg10.get(d))]
print("trades",len(recs),"avgR",round(np.mean([v['r'] for v in recs.values()]),3))
yr=pd.Series({d:v['r'] for d,v in recs.items()}); yr.index=pd.to_datetime(yr.index)
print(yr.groupby(yr.index.year).agg(['count','mean']).round(3).T.to_string())
COST=2.4+1.0  # fees + 2 ticks slippage per contract round trip
def window(ds,risk):
    bal=50000; hi=50000
    for d in ds:
        line=hi-2000
        v=recs.get(d)
        if v:
            n=int(risk//(v['stop']*2))
            if n>=1:
                bal+=n*(v['r']*v['stop']*2 - COST)
        if bal<=line: return 'fail'
        if bal>=53000: return 'pass'
        hi=max(hi,bal)
    return 'open'
W=21
for risk in (300,450,600,800):
    for nm,lo,hi_ in (("all 2015-25",0,len(dates)),("2021-25",dates.index(next(d for d in dates if d.year>=2021)),len(dates)),("2024-25",dates.index(next(d for d in dates if d.year>=2024)),len(dates))):
        res={'pass':0,'fail':0,'open':0}
        for s in range(lo,hi_-W,5):
            res[window(dates[s:s+W],risk)]+=1
        tot=sum(res.values()); print(f"risk ${risk} {nm:12s} pass {100*res['pass']/tot:4.0f}%  fail {100*res['fail']/tot:4.0f}%  timeout {100*res['open']/tot:4.0f}%  (n={tot})")
