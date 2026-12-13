"""Capacity sim (max 5 open, 56 calendar days) with point-in-time baselines (13 Dec 2026, run G).
P&L per trade = w x (x40 - same-stock any-day baseline in the same membership state, pead_pit.py) -> survivorship removed.
Variants: pead only (107, live tilt), pead + peadw strong (live config), pead + peadw capped at 2 of the 5 slots."""
import pandas as pd, numpy as np, yfinance as yf
mem=pd.read_csv('research/mission/sp500_members_wiki.csv'); mem['sym']=mem.Symbol.str.replace('.','-',regex=False)
added=dict(zip(mem.sym,pd.to_datetime(mem['Date added'],errors='coerce')))
def ev(f,src):
    e=pd.read_csv(f,parse_dates=['day']); e=e[(e.gap>=5)&(e.held)&(e.surprise>0)].dropna(subset=['x40']).copy()
    e['strong']=(e.gap>=10)|(e.surprise>=10); e['src']=src; return e
a=ev('research/mission/pead_events.csv','live'); b=ev('research/mission/pead_events_wide.csv','wide'); b=b[b.strong]
E=pd.concat([a,b]); E['added']=E.sym.map(added); E=E.dropna(subset=['added']); E['member']=E.day>=E.added
syms=sorted(E.sym.unique())
px=yf.download(syms+['SPY'],start='2003-06-01',progress=False,auto_adjust=True)['Close']
fx=(px.shift(-40)/px-1).sub(px['SPY'].shift(-40)/px['SPY']-1,axis=0)*100
P={'04-12':('2004','2012'),'13-19':('2013','2019'),'20-26':('2020','2026')}
per=lambda d: '04-12' if d.year<=2012 else ('13-19' if d.year<=2019 else '20-26')
base={}
for s in syms:
    if s not in fx: continue
    x=fx[s].dropna(); ad=added[s]
    for p,(lo,hi) in P.items():
        xx=x[lo:hi]; base[(s,p,True)]=xx[xx.index>=ad].mean(); base[(s,p,False)]=xx[xx.index<ad].mean()
E['per']=E.day.map(per); E['base']=[base.get((r.sym,r.per,r.member),np.nan) for r in E.itertuples()]
E=E.dropna(subset=['base']); E['edge']=E.x40-E.base
def sim(E,max_open=5,wide_cap=5,hold=56):
    E=E.assign(pri=(E.src=='live').astype(int)).sort_values(['day','pri','strong'],ascending=[True,False,False])
    op=[]; taken=[]
    for _,r in E.iterrows():
        op=[(d,s) for d,s in op if d>r.day]
        if len(op)>=max_open: continue
        if r.src=='wide' and sum(1 for _,s in op if s=='wide')>=wide_cap: continue
        op.append((r.day+pd.Timedelta(days=hold),r.src)); taken.append(r)
    T=pd.DataFrame(taken); T['w']=np.where(T.strong,0.10,0.05); return T
rows=[]
for nm,EE,cap in [('pead only (107)',E[E.src=='live'],5),('pead + peadw (live config)',E,5),('pead + peadw max 2 slots',E,2)]:
    T=sim(EE,wide_cap=cap)
    for p,(lo,hi) in P.items():
        g=T[(T.day>=lo)&(T.day<=hi+'-12-31')]; yrs=int(hi)-int(lo)+1
        rows.append(dict(variant=nm,per=p,trades_yr=round(len(g)/yrs,1),raw_pct_yr=round((g.w*g.x40).sum()/yrs,2),
                         pit_edge_pct_yr=round((g.w*g.edge).sum()/yrs,2),wide_share=round((g.src=='wide').mean()*100)))
D=pd.DataFrame(rows)
md=['# PEAD capacity sim with point-in-time baselines (13 Dec 2026, run G)','','raw = sum w*x40 per year (% of account, vs SPY); pit_edge = sum w*(x40 - same-stock baseline in the same S&P-membership state) = survivorship removed.','',D.to_markdown(index=False)]
open('research/mission/pead_pit_sim.md','w').write('\n'.join(md)+'\n'); print('\n'.join(md))
