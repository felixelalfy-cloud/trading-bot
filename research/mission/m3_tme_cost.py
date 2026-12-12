"""13 Dec 2026 (worker): tme cost sensitivity (0.03/0.05/0.10%/side) next to the core and alone."""
exec(open('m3_tlt_monthend_combo.py').read().split("rows=[]")[0])
base={p:stats(core.loc[a:b])['sharpe'] for p,a,b in [('2006-15','2006','2015'),('2016-26','2016','2026')]}
rows=[]
for cst in (0.0003,0.0005,0.001,0.002):
    sl=win*R['TLT']-win.diff().abs().fillna(0)*cst
    r={'cost_per_side_pct':cst*100}
    for p,a,b in [('2006-15','2006','2015'),('2016-26','2016','2026')]:
        r['alone_'+p]=stats(sl.loc[a:b])['sharpe']; r['dSharpe_'+p]=round(stats((core+0.5*sl).loc[a:b])['sharpe']-base[p],2)
    rows.append(r)
D=pd.DataFrame(rows); print(D.to_string())
open('m3_tme_cost.md','w').write('# tme cost sensitivity (13 Dec 2026)\n\n'+D.to_markdown(index=False)+'\n')
