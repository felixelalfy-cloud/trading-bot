"""13 Dec 2026 (worker): robustness of the month-end TLT sleeve: window 2..5 last days, w 0.5, delta Sharpe vs core;
also start offsets (exit 1 day after month end). Plus standalone per-year table for N=3."""
exec(open('m3_tlt_monthend_combo.py').read().split("rows=[]")[0])
rows=[]
base={p:stats(core.loc[a:b])['sharpe'] for p,a,b in [('2006-15','2006','2015'),('2016-26','2016','2026')]}
for N in (2,3,4,5):
  for shift in (0,1):
    wn=((n-rank)<N).astype(float).shift(shift).fillna(0)
    sl=wn*R['TLT']-wn.diff().abs().fillna(0)*COST
    r={'N':N,'exit_days_after_ME':shift}
    for p,a,b in [('2006-15','2006','2015'),('2016-26','2016','2026')]:
        r['dSharpe_'+p]=round(stats((core+0.5*sl).loc[a:b])['sharpe']-base[p],2)
        r['alone_'+p]=stats(sl.loc[a:b])['sharpe']
    rows.append(r)
D=pd.DataFrame(rows); print(D.to_string())
sl=win*R['TLT']-win.diff().abs().fillna(0)*COST
yr=(sl.loc['2003':].groupby(sl.loc['2003':].index.year).apply(lambda z:(1+z).prod()-1)*100).round(2)
print(yr.to_string()); print('losing years',(yr<0).sum(),'of',len(yr))
open('m3_tlt_monthend_robust.md','w').write('# Month-end TLT sleeve robustness (w 0.5 next to core; 13 Dec 2026)\n\n'+D.to_markdown(index=False)+
 '\n\n## Sleeve alone per year (%), N=3\n\n'+yr.to_frame('ret').T.to_markdown()+f'\n\nlosing years {(yr<0).sum()} of {len(yr)}\n')
