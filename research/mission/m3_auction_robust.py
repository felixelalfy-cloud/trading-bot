"""13 Dec 2026 (worker): pre-auction short robustness: windows -5..0, -4..0, -3..0, -2..0, -4..-1 (exit day before auction);
dSharpe next to core+tme per period (short TLT 0.5, cost 0.03%/side, borrow 0.5%/yr)."""
exec(open("m3_auction_sleeve.py").read().split("rows=[]\nfor nm")[0])
rows=[]
for lo,hi in [(-5,0),(-4,0),(-3,0),(-2,0),(-4,-1)]:
    sl=sleeve(lo,hi); r={'window':f'{lo}..{hi}'}
    for per,a,b in [('2006-12','2006','2012'),('2013-19','2013','2019'),('2020-26','2020','2026')]:
        r['d_'+per]=round(stats((base_r+0.5*sl).loc[a:b])['sharpe']-stats(base_r.loc[a:b])['sharpe'],2)
    rows.append(r)
D=pd.DataFrame(rows); print(D.to_string())
open('m3_auction_robust.md','w').write('# Pre-auction short: window robustness (dSharpe vs core+tme) (13 Dec 2026)\n\n'+D.to_markdown(index=False)+'\n')
