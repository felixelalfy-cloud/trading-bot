import sys; sys.path.insert(0,'.')
import pandas as pd, numpy as np, yfinance as yf, time
from trend import run
# ---------- PATH 2: PM13:30 on no-TREND-A days, fresh NQ 5m (last ~60 days) ----------
for i in range(3):
    x=yf.download('NQ=F',period='60d',interval='5m',progress=False,auto_adjust=False)
    if len(x): break
    time.sleep(10)
x.columns=[c[0] for c in x.columns]; x.index=x.index.tz_convert('America/New_York'); x=x.between_time('09:30','15:55')
res=[]
for d,g in x.groupby(x.index.date):
    t=list(g.index.strftime('%H:%M'))
    if '13:30' not in t or '10:30' not in t: continue
    tp=(g.High+g.Low+g.Close)/3; vw=(tp*g.Volume).cumsum()/g.Volume.cumsum()
    o=g.Open.iloc[0]
    def sg(k,th):
        i=t.index(k); p=g.Open.iloc[i]; v=vw.iloc[i-1]; mv=p/o-1
        return (1 if (mv>=th and p>v) else -1 if (mv<=-th and p<v) else 0), p
    a,_=sg('10:30',0.004); s,p=sg('13:30',0.005)
    if a==0 and s!=0: res.append((d,s*(g.Close.iloc[-1]-p)-1.5))
r=pd.Series(dict(res)); print(f'PATH2 fresh NQ 5m {x.index[0].date()}..{x.index[-1].date()}: PM13:30 no-A trades n={len(r)} mean {r.mean():.1f} pts total {r.sum():.0f} pts win {100*(r>0).mean():.0f}%')
# ---------- PATH 6: funded-phase payout sim (Elite Access 50K), v2 daily R ----------
A=run(at='10:30',th=0.004,tgtR=2).set_index('d').R; B=run(at='11:00',th=0.0,tgtR=3).set_index('d').R
days=sorted(set(pd.read_parquet('/home/claude/data/nq5_rth.parquet').index.date))
R=pd.Series(0.0,index=pd.to_datetime(days)); R=R.add(pd.Series(A.values,index=pd.to_datetime(A.index)),fill_value=0).add(pd.Series(B.values,index=pd.to_datetime(B.index)),fill_value=0)
Rv=R.values; rng=np.random.default_rng(1)
def funded(risk,dll=1000,dd=2000,buffer=2000,minpay=500,cap=2000,prof_day=250,cons=0.4,horizon=60,N=20000):
    out=dict(pay=0,breach=0,none=0,days=[] ,amt=[])
    for _ in range(N):
        k=rng.integers(0,len(Rv)-horizon); bal=0.0; peak=0.0; best=0.0; pdays=0; got=False
        for j in range(horizon):
            pnl=max(-dll, risk*Rv[k+j]); bal+=pnl
            if bal<=peak-dd: out['breach']+=1; got=True; break
            peak=max(peak,min(bal,100.0)) if False else max(peak,bal)  # EOD trailing
            peak=min(peak,dd+100) if False else peak
            if pnl>=prof_day: pdays+=1
            best=max(best,pnl)
            if j>=4 and pdays>=5 and bal>=buffer+minpay and best<=cons*bal:
                out['pay']+=1; out['days'].append(j+1); out['amt'].append(min(cap,bal-buffer)); got=True; break
        if not got: out['none']+=1
    return f"risk ${risk}: first payout {100*out['pay']/N:.0f}% (median day {np.median(out['days']) if out['days'] else 0:.0f}, avg ${np.mean(out['amt']) if out['amt'] else 0:.0f} x 90%) | breach {100*out['breach']/N:.0f}% | nothing in 60 days {100*out['none']/N:.0f}%"
for rk in [300,500,750]: print('PATH6',funded(rk))
print('PATH6 buffer 2500:',funded(500,buffer=2500))
