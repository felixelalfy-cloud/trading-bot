"""13 Dec 2026 (worker): pre-auction short as a sleeve. Short TLT 0.5 on return days -4..0 of each 30y auction (2013-26 only,
the dates we have), cost 0.03%/side, borrow 0.5%/yr on the days held. Next to core (MRD + 0.5 ROT) + tme 0.5.
Rule (same as other variants): add only if Sharpe +0.05 in BOTH 2013-19 and 2020-26. Placebo: same short on days -9..-5."""
exec(open('m3_tlt_monthend_combo.py').read().split("rows=[]")[0])
A=pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date)
tme=win*R['TLT']-win.diff().abs().fillna(0)*COST
base_r=core+0.5*tme
def sleeve(lo,hi):
    w=pd.Series(0.0,index=idx)
    for a in A:
        i=idx.searchsorted(a)
        if i<len(idx) and idx[i]==a: w.iloc[max(0,i+lo):i+hi+1]=1.0
    return -(w*R['TLT'])-w.diff().abs().fillna(0)*COST-w*0.005/252
rows=[]
for nm,(lo,hi) in {'pre -4..0':(-4,0),'placebo -9..-5':(-9,-5)}.items():
    sl=sleeve(lo,hi)
    for per,a,b in [('2006-12','2006','2012'),('2013-19','2013','2019'),('2020-26','2020','2026')]:
        rows.append(dict(sleeve=nm,period=per,base=stats(base_r.loc[a:b])['sharpe'],with_=stats((base_r+0.5*sl).loc[a:b])['sharpe'],alone=stats(sl.loc[a:b])['sharpe'],alone_cagr=stats(sl.loc[a:b])['cagr']))
D=pd.DataFrame(rows); D['d']=D.with_-D.base; print(D.round(2).to_string())
open('m3_auction_sleeve.md','w').write('# Pre-auction TLT short sleeve next to core+tme (13 Dec 2026)\n\n'+D.round(2).to_markdown(index=False)+'\n')
