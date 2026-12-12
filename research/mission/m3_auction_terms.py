"""12 Dec 2026 (worker): does the pre-auction weakness (days -4..0) also show for 10y / 20y / 7y / 5y auctions?
Same fixed window as the 30y test. Nominal only (no TIPS/FRN). Data: fiscaldata auctions_query since 2003 (auctions_notes_bonds_2003.csv).
Also 'clean' windows: auction windows that do NOT overlap a 30y window (the live sleeve), to see if there is anything extra."""
import pandas as pd, numpy as np, yfinance as yf
D=pd.read_csv('auctions_notes_bonds_2003.csv')
D=D[(D.inflation_index_security=='No')&(D.floating_rate=='No')]
D['g']=D.original_security_term.str.extract(r'^(\d+)-Year')[0].astype(float)
D['g']=D.g.map(lambda x: 30 if x>=29 else 20 if x>=19 else 10 if x>=9 else 7 if x>=7 else 5 if x>=5 else None)
A30=pd.to_datetime(pd.read_csv('auction_dates_30y.csv').date)
px=yf.download(['TLT','IEF','SPTL'],start='2005-10-01',auto_adjust=True,progress=False)['Close']; r=px.pct_change(); idx=r.index
def mask(dates):
    w=pd.Series(False,index=idx)
    for a in dates:
        i=idx.searchsorted(a)
        if i<len(idx) and idx[i]==a: w.iloc[max(0,i-4):i+1]=True
    return w
w30=mask(A30)
rows=[]
for g in [5,7,10,20,30]:
    m=mask(pd.to_datetime(D[D.g==g].auction_date).unique())
    for nm,mm in [('all',m),('not in 30y window',m&~w30)]:
        if g==30 and nm!='all': continue
        for s in ['TLT','IEF']:
            for per,a,b in [('2006-12','2006','2012'),('2013-19','2013','2019'),('2020-26','2020','2026')]:
                rr=r[s].loc[a:b].dropna(); M=mm.reindex(rr.index); O=~(m|w30).reindex(rr.index)
                x,o=rr[M],rr[O]
                if len(x)<20: continue
                t=(x.mean()-o.mean())/np.sqrt(x.var()/len(x)+o.var()/len(o))
                rows.append(dict(term=g,windows=nm,sym=s,per=per,n=len(x),bp=round(x.mean()*1e4,1),other_bp=round(o.mean()*1e4,1),diff_t=round(t,2)))
R=pd.DataFrame(rows); print(R.to_string())
open('m3_auction_terms.md','w').write('# Pre-auction window (days -4..0) by auction term (12 Dec 2026)\n\nother = days in no window of that term and no 30y window.\n\n'+R.to_markdown(index=False)+'\n')
