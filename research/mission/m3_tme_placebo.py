"""13 Dec 2026 (worker): placebo for tme. Is the Sharpe gain next to the core just 'any 3 days of TLT a month'?
Same sleeve (TLT 0.5, 3 return days) placed at every position k..k+2 of the month (k from the start), vs the month-end window."""
exec(open('m3_tlt_monthend_combo.py').read().split("rows=[]")[0])
base={p:stats(core.loc[a:b])['sharpe'] for p,a,b in [('2006-15','2006','2015'),('2016-26','2016','2026')]}
rows=[]
for k in list(range(1,18,2))+['ME']:
    if k=='ME': wn=((n-rank)<3).astype(float)
    else: wn=((rank>=k)&(rank<=k+2)).astype(float)
    sl=wn*R['TLT']-wn.diff().abs().fillna(0)*COST
    r={'window':'last 3' if k=='ME' else f'days {k}-{k+2}'}
    for p,a,b in [('2006-15','2006','2015'),('2016-26','2016','2026')]:
        r['dSharpe_'+p]=round(stats((core+0.5*sl).loc[a:b])['sharpe']-base[p],2)
    rows.append(r)
D=pd.DataFrame(rows); print(D.to_string())
open('m3_tme_placebo.md','w').write('# tme placebo: TLT 0.5 on other 3-day windows next to the core (13 Dec 2026)\n\n'+D.to_markdown(index=False)+'\n')
