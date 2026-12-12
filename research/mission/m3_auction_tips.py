"""12 Dec 2026 (worker): supply effect for TIPS? Window fixed in advance = return days -4..0 of each TIPS auction (5/10/30y,
incl. reopenings) in TIP and LTPZ/SCHP, vs days outside any TIPS window and outside 30y-nominal windows.
Also the nominal-adjusted spread TIP - IEF (pure real-yield supply)."""
import pandas as pd, numpy as np, yfinance as yf
D=pd.read_csv('auctions_notes_bonds_2003.csv'); T=pd.to_datetime(D[D.inflation_index_security=='Yes'].auction_date).unique()
A30=pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date)
px=yf.download(['TIP','SCHP','IEF','LTPZ'],start='2004-01-01',auto_adjust=True,progress=False)['Close']; r=px.pct_change()
r['TIP-IEF']=r.TIP-r.IEF
idx=r.index
def mask(dates):
    w=pd.Series(False,index=idx)
    for a in dates:
        i=idx.searchsorted(a)
        if i<len(idx) and idx[i]==a: w.iloc[max(0,i-4):i+1]=True
    return w
mt,m30=mask(T),mask(A30)
rows=[]
for s in ['TIP','SCHP','LTPZ','TIP-IEF']:
    for per,a,b in [('2004-12','2004','2012'),('2013-19','2013','2019'),('2020-26','2020','2026')]:
        rr=r[s].loc[a:b].dropna()
        if len(rr)<200: continue
        M=mt.reindex(rr.index); O=~(mt|m30).reindex(rr.index); x,o=rr[M],rr[O]
        t=(x.mean()-o.mean())/np.sqrt(x.var()/len(x)+o.var()/len(o))
        rows.append(dict(sym=s,per=per,n=len(x),bp=round(x.mean()*1e4,2),other_bp=round(o.mean()*1e4,2),diff_t=round(t,2)))
R=pd.DataFrame(rows); print(R.to_string()); print('TIPS auctions',len(T))
open('m3_auction_tips.md','w').write('# TIPS pre-auction window (days -4..0) (12 Dec 2026)\n\n'+R.to_markdown(index=False)+f'\n\nTIPS auctions since 2003: {len(T)}\n')
