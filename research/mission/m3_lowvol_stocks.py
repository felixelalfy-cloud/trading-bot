"""Low-volatility anomaly on the 346 live names: each month-end rank by 126d daily vol; long lowest quintile (EW),
compare to EW universe and QQQ with beta-adjusted alpha. Cost 0.06% x turnover. Periods 2006-15 / 2016-26."""
import pandas as pd, numpy as np
px=pd.read_parquet('/tmp/claude-0/px/close.parquet')
d=px.pct_change(); uni=[c for c in px.columns if c not in ('SPY','QQQ')]
vol=d[uni].rolling(126,min_periods=100).std()
me=px.resample('ME').last().index
m=px.resample('ME').last().pct_change()
rows=[];prev=set()
for i in range(len(me)-1):
    t0,t1=me[i],me[i+1]
    if t1.year<2006: continue
    v=vol.loc[:t0].iloc[-1].dropna(); r=m.loc[t1,uni]; v=v[r.reindex(v.index).notna()]
    if len(v)<50: continue
    n=len(v)//5; lo=set(v.nsmallest(n).index); hi=set(v.nlargest(n).index)
    turn=len(lo-prev)/n; prev=lo
    rows.append(dict(dt=t1,lo=r[list(lo)].mean()-0.0006*turn*2,hi=r[list(hi)].mean(),ew=r.dropna().mean(),qqq=m.loc[t1,'QQQ'],turn=turn))
o=pd.DataFrame(rows).set_index('dt')
L=['# Low-volatility stocks (346 live names, lowest 126d-vol quintile)','','| period | lowvol CAGR | Sharpe | maxDD | EW CAGR | EW Sharpe | QQQ CAGR | alpha vs EW %/yr | t | beta | alpha vs QQQ %/yr | t |','|---|---|---|---|---|---|---|---|---|---|---|---|']
def reg(y,x):
    X=np.c_[np.ones(len(x)),x]; b=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@b
    se=np.sqrt(np.linalg.inv(X.T@X)[0,0]*e.var(ddof=2)); return b[0]*1200,b[0]/se,b[1]
for a,b in [(2006,2015),(2016,2026)]:
    s=o[(o.index.year>=a)&(o.index.year<=b)]
    cg=lambda x:((1+x).prod()**(12/len(x))-1)*100; sh=lambda x:x.mean()/x.std()*np.sqrt(12)
    eq=(1+s.lo).cumprod(); dd=(eq/eq.cummax()-1).min()*100
    a1,t1,b1=reg(s.lo.values,s.ew.values); a2,t2,_=reg(s.lo.values,s.qqq.values)
    L.append(f'| {a}-{b} | {cg(s.lo):.1f} | {sh(s.lo):.2f} | {dd:.0f} | {cg(s.ew):.1f} | {sh(s.ew):.2f} | {cg(s.qqq):.1f} | {a1:.1f} | {t1:.2f} | {b1:.2f} | {a2:.1f} | {t2:.2f} |')
L.append(f'\nMonthly turnover {o.turn.mean()*100:.0f}%.')
open('/home/claude/trading-bot/research/mission/m3_lowvol_stocks.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
