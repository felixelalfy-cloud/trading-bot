"""Batch 1 (12 Dec 2026, chat): (a) MRD on unseen symbols, (b) overnight vs intraday split, (c) pre-holiday, (d) weekly sector momentum."""
import sys, numpy as np, pandas as pd
sys.path.insert(0,'research/mission'); from lib import rsi2, stats, alpha
px=pd.read_pickle('/tmp/px2.pkl'); C,H,L,O=px['Close'],px['High'],px['Low'],px['Open']
q=C['QQQ'].pct_change().shift(-1)
P=[('2005','2015'),('2016','2026')]
def show(title,rows): print(f"\n### {title}\n"); print(pd.DataFrame(rows).to_markdown(index=False))
# (a) MRD live rule on unseen symbols
rows=[]
for s in ['DIA','XLY','SOXX','EFA','EWG','XLF','XLI','XLV','IWM','SPY']:
    c,h,l=C[s],H[s],L[s]; ibs=(c-l)/(h-l).replace(0,np.nan)
    on=((ibs<.3)|((rsi2(c)<20)&(c>c.rolling(200).mean()))).astype(float)
    r=on*c.pct_change().shift(-1)-on.diff().abs().fillna(0)*0.0003
    for a,b in P: rows.append(dict(sym=s,period=f'{a}-{b}',**stats(r.loc[a:b]),**alpha(r.loc[a:b],q)))
show("(a) MRD live rule on symbols it was never fit on (cost 0.03%/side)",rows)
# (b) overnight (close->open) vs intraday (open->close), QQQ/SPY
rows=[]
for s in ['QQQ','SPY','IWM']:
    on=(O[s]/C[s].shift(1)-1); intr=(C[s]/O[s]-1)
    for nm,r,c in [('overnight',on,0.0003),('intraday',intr,0.0003)]:
        rr=r-2*c
        for a,b in P: rows.append(dict(sym=s,leg=nm,period=f'{a}-{b}',**stats(rr.loc[a:b]),gross_mean_bp=round(r.loc[a:b].mean()*1e4,2)))
show("(b) Overnight vs intraday (round trip cost 0.06% every day)",rows)
# (c) pre-holiday: day before NYSE holidays (gap > 1 business day ahead, not a weekend)
idx=C.index; nxt=pd.Series(idx[1:].append(pd.DatetimeIndex([idx[-1]+pd.Timedelta(days=1)])),index=idx)
gapdays=(nxt-pd.Series(idx,index=idx)).dt.days
prehol=((gapdays>=2)&(pd.Series(idx.dayofweek,index=idx)!=4))|((gapdays>=4))
rows=[]
for s in ['QQQ','SPY']:
    r=C[s].pct_change().shift(-1)   # buy close day before pre-holiday? simpler: hold on pre-holiday day: buy close t-1, sell close t
    rr=C[s].pct_change().where(prehol.shift(0).reindex(C.index).fillna(False),0)-0.0006*prehol.astype(float)
    for a,b in P:
        z=C[s].pct_change().loc[a:b][prehol.loc[a:b]]
        rows.append(dict(sym=s,period=f'{a}-{b}',n=len(z),mean_bp=round(z.mean()*1e4,1),t=round(z.mean()/z.std()*len(z)**.5,2),all_days_mean_bp=round(C[s].pct_change().loc[a:b].mean()*1e4,1)))
show("(c) Return ON the trading day before a holiday/long weekend",rows)
# (d) weekly sector momentum: top-3 of 9 SPDR sectors by 12-week return (skip last week), rebalance Fridays
sec=['XLK','XLF','XLE','XLV','XLI','XLP','XLU','XLY','XLB']
W=C[sec].resample('W-FRI').last(); mom=W.shift(1)/W.shift(13)-1
ranks=mom.rank(axis=1,ascending=False); w=(ranks<=3).astype(float)/3
wr=W.pct_change().shift(-1); turn=w.diff().abs().sum(axis=1)
r=(w*wr).sum(axis=1)-turn*0.0003
spyw=C['SPY'].resample('W-FRI').last().pct_change().shift(-1)
rows=[]
for a,b in P:
    z=r.loc[a:b]; s_=spyw.loc[a:b]
    f=lambda x: dict(cagr=round(((1+x).prod()**(52/len(x))-1)*100,1),sharpe=round(x.mean()/x.std()*52**.5,2),maxdd=round(((1+x).cumprod()/(1+x).cumprod().cummax()-1).min()*100,1),t=round(x.mean()/x.std()*len(x)**.5,2))
    ex=(z-s_).dropna()
    rows.append(dict(period=f'{a}-{b}',**{'strat_'+k:v for k,v in f(z.dropna()).items()},spy_cagr=f(s_.dropna())['cagr'],excess_t=round(ex.mean()/ex.std()*len(ex)**.5,2)))
show("(d) Weekly sector momentum top-3 vs SPY",rows)
