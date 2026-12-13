"""Stock-level same-calendar-month seasonality (Heston-Sadka) on the 346 live PEAD names.
Each month: rank by mean return in the same calendar month over the prior 5-20 years; long top decile,
equal weight, vs equal-weight universe. Cost 0.03%/side, full turnover. Periods fixed: 2006-15 / 2016-26."""
import pandas as pd, numpy as np, sys
px=pd.read_parquet(sys.argv[1] if len(sys.argv)>1 else '/tmp/claude-0/px/close.parquet')
m=px.resample('ME').last().pct_change()
uni=[c for c in m.columns if c not in ('SPY','QQQ')]
r=m[uni]
out=[]
for i,dt in enumerate(r.index):
    if dt.year<2006: continue
    hist=r[(r.index.month==dt.month)&(r.index<dt)].tail(20)
    cnt=hist.notna().sum(); mu=hist.mean()[cnt>=5]
    cur=r.loc[dt].dropna(); mu=mu.reindex(cur.index).dropna()
    if len(mu)<50: continue
    n=max(5,len(mu)//10)
    top=mu.nlargest(n).index; bot=mu.nsmallest(n).index
    out.append(dict(dt=dt,top=cur[top].mean()-0.0006,bot=cur[bot].mean(),ew=cur.mean(),qqq=m.loc[dt,'QQQ'],n=len(mu)))
o=pd.DataFrame(out).set_index('dt'); o['ex']=o.top-o.ew; o['ls']=o.top-o.bot
lines=['# Stock-level calendar-month seasonality (346 live names)','',
 'Top decile by same-month history vs equal weight, after 0.06% round trip. Survivorship: current names (affects both legs).','',
 '| period | months | top CAGR | EW CAGR | excess %/yr | t | long-short %/yr | t |','|---|---|---|---|---|---|---|---|']
for a,b in [(2006,2015),(2016,2026)]:
    s=o[(o.index.year>=a)&(o.index.year<=b)]
    f=lambda x:(1+x).prod()**(12/len(x))-1
    t=lambda x:x.mean()/x.std()*np.sqrt(len(x))
    lines.append(f'| {a}-{b} | {len(s)} | {f(s.top)*100:.1f} | {f(s.ew)*100:.1f} | {s.ex.mean()*1200:.1f} | {t(s.ex):.2f} | {s.ls.mean()*1200:.1f} | {t(s.ls):.2f} |')
yr=o.groupby(o.index.year).ex.sum()*100
lines+=['','Excess per year (%): '+', '.join(f'{y}:{v:+.1f}' for y,v in yr.items())]
open('research/mission/m3_stock_season.md','w').write('\n'.join(lines)+'\n'); print('\n'.join(lines))
# robustness: beta-adjusted alpha of top vs EW, full-sample t
X=np.c_[np.ones(len(o)),o.ew.values]
for a,b in [(2006,2015),(2016,2026),(2006,2026)]:
    s=o[(o.index.year>=a)&(o.index.year<=b)]
    X=np.c_[np.ones(len(s)),s.ew.values]; y=s.top.values
    beta,res=np.linalg.lstsq(X,y,rcond=None)[0],None
    e=y-X@beta; se=np.sqrt(e.var(ddof=2)/len(s))*1  # approx se of alpha
    se=np.sqrt(np.linalg.inv(X.T@X)[0,0]*e.var(ddof=2))
    l=f'beta-adj {a}-{b}: alpha {beta[0]*1200:.1f}%/yr t {beta[0]/se:.2f}, beta {beta[1]:.2f}'
    print(l); open('research/mission/m3_stock_season.md','a').write('\n'+l+'\n')
