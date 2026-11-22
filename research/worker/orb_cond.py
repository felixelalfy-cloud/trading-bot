"""22 Nov 2026 night: Felix's ORB 30 rule (same engine as orb_long.py: 40-pt cap = 0.0615 x ATR10, 3R target, entry first 5-min close
outside 9:30-10:00 before 11:30, cost 1.2 pts) split by the situation of the coming week:
 - Thanksgiving week (Mon-Wed + Black Friday half day; half day exits 12:55 NY)
 - after a big down week (NQ last 5 days <= -6%) / after a big down day (prev day <= -3%)
 - high-vol regime (ATR% top quintile) as the control.
Also: does a long-only or short-only bias help in those cells? Question: should Felix change anything this week. Sanity check on 10 yrs only."""
import pandas as pd, numpy as np, datetime as dt
b=pd.read_parquet('/home/claude/data/nq5_rth.parquet')
BY={d:g for d,g in b.groupby(b.index.date) if len(g)>=40}; DAYS=sorted(BY)
rng={d:BY[d].high.max()-BY[d].low.min() for d in DAYS}; cls={d:BY[d].close.iloc[-1] for d in DAYS}
def tg_day(y):
    d=dt.date(y,11,1); th=[d+dt.timedelta(i) for i in range(30) if (d+dt.timedelta(i)).weekday()==3]; return th[3]
TGW=set()
for y in range(2015,2026):
    t=tg_day(y); TGW|={t-dt.timedelta(3),t-dt.timedelta(2),t-dt.timedelta(1),t+dt.timedelta(1)}
COST=1.2; rows=[]
for i,d in enumerate(DAYS):
    if i<10: continue
    g=BY[d]; atr=np.mean([rng[p] for p in DAYS[i-10:i]])
    half=len(g)<70; endt='12:55' if half else '15:55'
    r1=(cls[DAYS[i-1]]/cls[DAYS[i-2]]-1)*100; r5=(cls[DAYS[i-1]]/cls[DAYS[i-6]]-1)*100
    t=g.index.strftime('%H:%M'); orb=g[t<'10:00']; hi,lo=orb.high.max(),orb.low.min(); aft=g[t>='10:00']
    for k in range(len(aft)-1):
        if aft.index[k].strftime('%H:%M')>='11:30': break
        c=aft.close.iloc[k]; side=1 if c>hi else (-1 if c<lo else 0)
        if not side: continue
        e=aft.open.iloc[k+1]; st=max(min(abs(e-(lo if side>0 else hi)),0.0615*atr),0.015*atr); stop=e-side*st; tgt=e+side*3*st; ex=None
        for ts,cb in aft.iloc[k+1:].iterrows():
            if ts.strftime('%H:%M')>=endt: ex=cb.open; break
            if (side>0 and cb.low<=stop) or (side<0 and cb.high>=stop): ex=stop; break
            if (side>0 and cb.high>=tgt) or (side<0 and cb.low<=tgt): ex=tgt; break
        if ex is None: ex=aft.close.iloc[-1]
        rows.append(dict(d=d,yr=d.year,side=side,R=(side*(ex-e)-COST)/st,tgw=d in TGW,half=half,r1=r1,r5=r5,atrp=atr/g.open.iloc[0]*100)); break
R=pd.DataFrame(rows); R['q']=pd.qcut(R.atrp,5,labels=False)
def s(m,lab):
    r=R[m].R
    if len(r)<3: print(f'{lab:34s} n {len(r)}'); return
    a=R[m&(R.yr<=2020)].R.mean(); bb=R[m&(R.yr>=2021)].R.mean()
    L=R[m&(R.side>0)].R; S=R[m&(R.side<0)].R
    print(f'{lab:34s} n {len(r):4d} avg {r.mean():+.3f}R t {r.mean()/r.std()*np.sqrt(len(r)):+.1f} win {(r>0).mean():.0%} | 15-20 {a:+.3f} 21-25 {bb:+.3f} | long {L.mean():+.3f} (n{len(L)}) short {S.mean():+.3f} (n{len(S)}) | worst {r.min():+.2f}')
s(R.yr>0,'all days')
s(R.q==4,'high vol (ATR% top 20%)')
s(R.tgw,'Thanksgiving week (4 days)')
s(R.tgw&~R.half,'  Mon-Wed')
s(R.half,'  half days (Black Fri etc.)')
s(R.r5<=-6,'after 5-day NQ <= -6%')
s(R.r5<=-4,'after 5-day NQ <= -4%')
s(R.r1<=-3,'after prev day <= -3%')
s((R.r1<=-3)&(R.q==4),'after prev day <= -3% & high vol')
print('\nThanksgiving-week trades:'); print(R[R.tgw][['d','side','R','r5']].to_string(index=False))
print()
for th in [-1,-1.5,-2,-3]:
    s(R.r1<=th,f'prev day <= {th}%'); s((R.r1<=th)&(R.q==4),f'prev day <= {th}% & high vol'); s((R.r1>th)&(R.q==4),f'prev day > {th}% & high vol')
