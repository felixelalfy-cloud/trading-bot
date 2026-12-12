"""13 Dec 2026 (worker): is the month-end bond window stronger when stocks beat bonds that month (pension rebalancing buys bonds)?
Split TLT/IEF window (last 3 days) by sign of SPY MTD - TLT MTD at the close of day -4. 2003-15 / 2016-26."""
import yfinance as yf, pandas as pd, numpy as np
px=yf.download(['SPY','TLT','IEF'],start='2002-08-01',auto_adjust=True,progress=False)['Close'].dropna()
idx=px.index; ym=idx.to_period('M'); r=px.pct_change()
rk=pd.Series(1,index=idx).groupby(ym).cumsum(); n=pd.Series(1,index=idx).groupby(ym).transform('sum')
prev=px.groupby(ym).transform('first')/(1+r.groupby(ym).transform('first'))
mtd=px/prev-1; d4=(n-rk)==3
rows=[]
for s in ['TLT','IEF']:
    win_ret=(r[s].where((n-rk)<3)).groupby(ym).sum()
    cond=(mtd['SPY']-mtd['TLT'])[d4]; cond.index=cond.index.to_period('M')
    D=pd.DataFrame({'w':win_ret,'c':cond}).dropna()
    for per,(a,b) in {'03-15':(2003,2015),'16-26':(2016,2026)}.items():
        x=D[(D.index.year>=a)&(D.index.year<=b)]; up=x[x.c>0].w; dn=x[x.c<=0].w
        t=(up.mean()-dn.mean())/np.sqrt(up.var()/len(up)+dn.var()/len(dn))
        rows.append(dict(sym=s,per=per,stocks_beat_bonds_bp=round(up.mean()*1e4,1),n_up=len(up),bonds_beat_stocks_bp=round(dn.mean()*1e4,1),n_dn=len(dn),diff_t=round(t,2)))
R=pd.DataFrame(rows); print(R.to_string())
open('m3_tme_conditional.md','w').write('# tme window conditional on stocks vs bonds MTD (3-day sum, bp) (13 Dec 2026)\n\n'+R.to_markdown(index=False)+'\n')
