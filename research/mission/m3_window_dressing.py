"""13 Dec 2026 (worker): quarter-end window dressing. Fixed in advance: at the close 6 trading days before quarter end, take the 30
best YTD stocks of the 346 large caps; their excess vs the equal-weight 346 over the last 5 days of the quarter (IN) and the first
5 days of the next quarter (AFTER). Control: the same at non-quarter month ends (lookback = return since that year's start)."""
import pandas as pd, numpy as np
C=pd.read_pickle('/tmp/claude-0/pead_oc.pkl')['Close'].drop(columns='SPY'); idx=C.index
ym=idx.to_period('M'); last=pd.Series(idx,index=idx).groupby(ym).transform('max')==idx
li=np.where(last)[0]; rows=[]
for i in li:
    if i<260 or i+6>=len(idx): continue
    d=idx[i]; i0=i-5
    ystart=idx[idx.searchsorted(pd.Timestamp(d.year,1,1))-1]
    ytd=C.iloc[i0]/C.loc[ystart]-1; ytd=ytd.dropna()
    if len(ytd)<100: continue
    top=ytd.nlargest(30).index
    r_in=C.iloc[i]/C.iloc[i0]-1; r_af=C.iloc[i+5]/C.iloc[i]-1
    rows.append(dict(day=d,q=d.month in (3,6,9,12),IN=(r_in[top].mean()-r_in.mean())*100,AFTER=(r_af[top].mean()-r_af.mean())*100))
D=pd.DataFrame(rows); D['per']=pd.cut(D.day.dt.year,[2000,2012,2019,2030],labels=['04-12','13-19','20-26'])
out=D.groupby(['per','q'],observed=True).agg(n=('IN','size'),IN=('IN','mean'),IN_sd=('IN','std'),AFTER=('AFTER','mean'),AF_sd=('AFTER','std')).reset_index()
out['IN_t']=out.IN/out.IN_sd*np.sqrt(out.n); out['AFTER_t']=out.AFTER/out.AF_sd*np.sqrt(out.n)
out=out.drop(columns=['IN_sd','AF_sd']).round(2); print(out.to_string())
open('m3_window_dressing.md','w').write('# Quarter-end window dressing: top-30 YTD stocks vs equal weight, % over 5 days (13 Dec 2026)\n\nq=True quarter ends, False other month ends (control).\n\n'+out.to_markdown(index=False)+'\n')
