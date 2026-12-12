"""13 Dec 2026 (worker): non-earnings gaps on the 346 large caps (news drift). Fixed in advance:
UP: open/prev close >= +5% and close > open, no earnings release within +-3 trading days -> buy close, hold 40d.
DOWN: open/prev close <= -5% and close < open (no recovery), no earnings nearby -> buy close (reversal bet), hold 40d.
Edge = 40d excess vs SPY minus the stock's any-day mean. Periods 04-12/13-19/20-26. Cost not included (0.1%/trade would apply)."""
import pandas as pd, numpy as np
px=pd.read_pickle('/tmp/claude-0/pead_oc.pkl'); C=px['Close']; O=px['Open']; spy=C['SPY']; names=[c for c in C.columns if c!='SPY']
E=pd.concat([pd.read_csv(f,parse_dates=['day']) for f in ['pead_events.csv','pead_events_wide.csv']])
idx=C.index; H=40
fwd=(C.shift(-H)/C-1).sub(spy.shift(-H)/spy-1,axis=0)
gap=O/C.shift(1)-1
near=pd.DataFrame(False,index=idx,columns=names)
for s,g in E.groupby('sym'):
    if s not in near: continue
    for d in g.day:
        i=idx.searchsorted(d); near.iloc[max(0,i-3):i+4, near.columns.get_loc(s)]=True
rows=[]
for side in ['UP','DOWN']:
    m=(gap[names]>=0.05)&(C[names]>O[names]) if side=='UP' else (gap[names]<=-0.05)&(C[names]<O[names])
    m=m&~near&fwd[names].notna()
    st=m.stack(); st=st[st]
    ed=pd.Series([fwd.at[d,s]-fwd[s].mean() for d,s in st.index],index=st.index)*100
    df=ed.reset_index(); df.columns=['day','sym','edge']
    df['per']=pd.cut(df.day.dt.year,[2000,2012,2019,2030],labels=['04-12','13-19','20-26'])
    for per,g in df.groupby('per',observed=True):
        mm=g.groupby(g.day.dt.to_period('M')).edge.mean()
        rows.append(dict(side=side,per=per,n=len(g),edge=round(g.edge.mean(),2),t_month_clustered=round(mm.mean()/mm.std()*np.sqrt(len(mm)),2)))
R=pd.DataFrame(rows); print(R.to_string())
open('m3_news_gap.md','w').write('# Non-earnings 5% gaps on 346 large caps, 40d edge after baseline (13 Dec 2026)\n\n'+R.to_markdown(index=False)+'\n')
