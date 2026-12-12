"""Robustness for PEAD rule: (1) quarter-clustered t (one number per calendar quarter), (2) real portfolio simulation:
each event -> buy at reaction-day close, weight w of equity, hold H days, max K open; idle cash earns 0; cost 0.05%/side."""
import pandas as pd, numpy as np, yfinance as yf, sys
D = pd.read_csv('research/mission/pead_events.csv', parse_dates=['day'])
rule = (D.gap >= 5) & D.held & (D.surprise > 0)
P = [('2004-2012','2004','2012-12-31'),('2013-2019','2013','2019-12-31'),('2020-2026','2020','2026-12-31')]
print("### (1) Quarter-clustered t (mean excess of the rule's events per quarter, minus all-event baseline that quarter), hold 40d\n")
out=[]
for per,a,b in P:
    x=D[(D.day>=a)&(D.day<=b)].copy(); x['q']=x.day.dt.to_period('Q')
    ev=x[rule.loc[x.index]].groupby('q').x40.mean(); base=x.groupby('q').x40.mean()
    z=(ev-base.reindex(ev.index)).dropna()
    out.append(dict(period=per,quarters=len(z),mean_edge=round(z.mean(),2),t=round(z.mean()/z.std()*len(z)**.5,2),pos_quarters=f"{(z>0).mean()*100:.0f}%"))
print(pd.DataFrame(out).to_markdown(index=False))
ev = D[rule].sort_values('day')
px = yf.download(sorted(ev.sym.unique())+['SPY'], start='2003-06-01', auto_adjust=True, progress=False)['Close']
idx = px.index
def sim(H=40, w=0.10, K=10, cost=0.0005):
    eq = pd.Series(0.0, index=idx); ret = pd.Series(0.0, index=idx); open_ = []
    evd = {}
    for _, r in ev.iterrows(): evd.setdefault(r.day, []).append(r.sym)
    daily = px.pct_change()
    for i, d in enumerate(idx):
        r = 0.0
        for p in open_: r += p['w'] * (daily.at[d, p['s']] if np.isfinite(daily.at[d, p['s']]) else 0)
        # exits
        keep=[]
        for p in open_:
            if i - p['i'] >= H: r -= p['w']*cost
            else: keep.append(p)
        open_ = keep
        for s in evd.get(d, []):
            if len(open_) < K: open_.append(dict(s=s, i=i, w=w)); r -= w*cost
        ret.iloc[i] = r
    return ret
r = sim(); spy = px['SPY'].pct_change().fillna(0)
def st(x):
    x=x.dropna(); eq=(1+x).cumprod(); n=len(x)
    return dict(cagr=round((eq.iloc[-1]**(252/n)-1)*100,1), sharpe=round(x.mean()/x.std()*252**.5,2), maxdd=round((eq/eq.cummax()-1).min()*100,1))
print("\n### (2) Portfolio: 10% per trade, max 10 open, 40-day hold, cash idle (no interest), 0.05%/side\n")
rows=[]
for per,a,b in P:
    x=r.loc[a:b]; s=spy.loc[a:b]
    X=np.column_stack([np.ones(len(x)),s.values]); bta=np.linalg.lstsq(X,x.values,rcond=None)[0]; e=x.values-X@bta
    se=np.sqrt((e@e)/(len(x)-2)*np.linalg.inv(X.T@X).diagonal())
    rows.append(dict(period=per,**{'strat_'+k:v for k,v in st(x).items()},**{'spy_'+k:v for k,v in st(s).items()},beta=round(bta[1],2),alpha_yr=round(bta[0]*252*100,1),alpha_t=round(bta[0]/se[0],2),avg_invested=f"{(r.loc[a:b]!=0).mean()*100:.0f}% days"))
print(pd.DataFrame(rows).to_markdown(index=False))
