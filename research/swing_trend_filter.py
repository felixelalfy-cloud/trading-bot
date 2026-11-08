import yfinance as yf, pandas as pd, numpy as np, time
for i in range(3):
    q=yf.download('QQQ',period='max',interval='1d',progress=False,auto_adjust=True)
    b=yf.download('BIL',period='max',interval='1d',progress=False,auto_adjust=True)
    if len(q): break
    time.sleep(15)
q.columns=[c[0] for c in q.columns]; q.to_pickle('/home/claude/data/qqq_d.pkl')
r=q.Close.pct_change(); rf=0.02/252  # cash yield approx
vol=r.rolling(20).std()*np.sqrt(252)
ibs=(q.Close-q.Low)/(q.High-q.Low)
on=np.zeros(len(q),bool); st=False
for i in range(1,len(q)):
    if st and q.Close.iloc[i]>q.High.iloc[i-1]: st=False
    elif not st and ibs.iloc[i]<0.1: st=True
    on[i]=st
on=pd.Series(on,index=q.index)
ma200=q.Close.rolling(200).mean()
def run(core_on=True,boost=1.0,cap=2.0,trend=False,vt=0.20,cost=0.0003,margin=0.01):
    core=(vt/vol).clip(upper=1.0) if core_on else pd.Series(1.0,index=q.index)
    if trend: core=core.where(q.Close>ma200, core*0.0)
    w=(core+boost*on.astype(float)).clip(upper=cap).shift(1).fillna(0)  # decided at close, held next day
    lev=(w-1).clip(lower=0); cash=(1-w).clip(lower=0)
    ret=w*r+cash*rf-lev*(rf+margin/252)-cost*w.diff().abs().fillna(0)
    return ret.fillna(0)
def m(x,name):
    x=x[x.index>='2000-01-01']; eq=(1+x).cumprod(); dd=(eq/eq.cummax()-1).min()
    seg=lambda a,b: 100*((1+x[(x.index>=a)&(x.index<b)]).prod()**(252/max(1,len(x[(x.index>=a)&(x.index<b)])))-1)
    print(f'{name:38s} CAGR {100*(eq.iloc[-1]**(252/len(x))-1):5.1f}% Sharpe {x.mean()/x.std()*np.sqrt(252):.2f} maxDD {100*dd:5.1f}% | 2000-12 {seg("2000","2013"):5.1f}% 2013-20 {seg("2013","2021"):5.1f}% 2021-26 {seg("2021","2027"):5.1f}% | last 1y {seg(str(x.index[-1]-pd.Timedelta(days=365))[:10],"2027"):5.1f}%')
m(r.fillna(0),'Buy & hold QQQ')
m(run(),'swing v3 (vol core + IBS boost, cap 2)')
m(run(boost=0,cap=1),'vol core only')
m(run(core_on=False,cap=2),'B&H + IBS boost')
m(run(trend=True),'v3 + core off below 200d')
m(run(cap=1.5),'v3 cap 1.5')
m(run(boost=0.5,cap=1.5),'v3 boost 0.5')
print('--- neighbours of the trend filter ---')
for n in [100,150,200,250]:
    ma=q.Close.rolling(n).mean()
    for k in [0.0,0.5]:
        core=(0.2/vol).clip(upper=1.0); core=core.where(q.Close>ma, core*k)
        w=(core+on.astype(float)).clip(upper=2).shift(1).fillna(0); lev=(w-1).clip(lower=0); cash=(1-w).clip(lower=0)
        ret=(w*r+cash*rf-lev*(rf+0.01/252)-0.0003*w.diff().abs().fillna(0)).fillna(0)
        m(ret,f'MA{n} core x{k} below')
# 8 Nov 2026: protective-stop retest (daily approx: stopped -> return to stop price, flat rest of day):
# MA200 + no stop: CAGR 23.1% Sharpe 0.92 maxDD -42% | stop 2%: 17.6% 0.79 -56% | 3%: 19.2% 0.81 -50% | 4%: 19.1% 0.80 -50%
# -> protective stop removed from swing_v3.py.
