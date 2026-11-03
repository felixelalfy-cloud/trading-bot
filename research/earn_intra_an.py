import pandas as pd, numpy as np, os
d=pd.read_csv('earn_ds.csv',parse_dates=['react_day'])
d=d[(d.react_day>='2024-11-15')&(d.gap.abs()>=3)]
COST=0.10  # % round trip
rows=[]
for _,e in d.iterrows():
    f=f"h1/{e.ticker}.csv"
    if not os.path.exists(f): continue
    x=pd.read_csv(f,index_col=0,parse_dates=True)
    x.index=pd.to_datetime(x.index,utc=True).tz_convert("America/New_York")
    t=x[x.index.date==e.react_day.date()]
    if len(t)<6: continue
    O1,H1,L1,C1=t.Open.iloc[0],t.High.iloc[0],t.Low.iloc[0],t.Close.iloc[0]
    rest=t.iloc[1:]; close=t.Close.iloc[-1]
    dn=e.gap<0
    green=C1>O1
    # bot-style continuation via stop entry at the first-hour extreme in gap direction
    if dn:
        trig=(rest.Low<L1).any(); risk=(H1-L1)/L1*100
        cont=((L1-close)/L1*100-COST) if trig else np.nan
        # stop hit check: after trigger, any high >= H1 -> -risk
        if trig:
            i=np.argmax((rest.Low<L1).values); after=rest.iloc[i:]
            if (after.High>=H1).any(): cont=-risk-COST
    else:
        trig=(rest.High>H1).any(); risk=(H1-L1)/H1*100
        cont=((close-H1)/H1*100-COST) if trig else np.nan
        if trig:
            i=np.argmax((rest.High>H1).values); after=rest.iloc[i:]
            if (after.Low<=L1).any(): cont=-risk-COST
    # 10:30 entry in direction of first-hour candle, exit close
    m=(close-C1)/C1*100  # long return from 10:30
    rows.append(dict(t=e.ticker,day=e.react_day.date(),gap=e.gap,dn=dn,green=green,fh=(C1-O1)/O1*100,
                     risk=risk,cont=cont,trig=trig,long1030=m-COST,short1030=-m-COST,day_low_first=(t.Low.idxmin()==t.index[0]),
                     day_hi_first=(t.High.idxmax()==t.index[0])))
r=pd.DataFrame(rows); r.to_csv("earn_intra_rows.csv",index=False)
def s(x,name):
    x=x.dropna(); 
    if len(x)<5: print(f"{name:55} n={len(x)}"); return
    print(f"{name:55} n={len(x):3} mean {x.mean():+.2f}%  win {np.mean(x>0)*100:3.0f}%  t {x.mean()/x.std()*np.sqrt(len(x)):+.2f}")
for lab,sub in [("GAP DOWN >=3%",r[r.dn]),("GAP DOWN >=6%",r[r.dn&(r.gap<=-6)]),("GAP UP >=3%",r[~r.dn]),("GAP UP >=6%",r[~r.dn&(r.gap>=6)])]:
    print("==",lab,len(sub))
    s(sub.cont,"continuation stop-entry at 1st-hour extreme")
    s(sub[sub.green].long1030,"1st hour GREEN -> long 10:30 to close")
    s(sub[~sub.green].long1030,"1st hour RED   -> long 10:30 to close")
    s(sub[sub.green].short1030,"1st hour GREEN -> short 10:30")
    s(sub[~sub.green].short1030,"1st hour RED   -> short 10:30")
    print("   day low set in 1st hour %.0f%%, day high in 1st hour %.0f%%"%(sub.day_low_first.mean()*100,sub.day_hi_first.mean()*100))
# split halves for the strongest
r=r.sort_values("day"); h=len(r)//2
for nm,sub in [("1st half",r.iloc[:h]),("2nd half",r.iloc[h:])]:
    g=sub[sub.dn&sub.green]; print(nm,"gapdown+green long:",len(g),round(g.long1030.mean(),2), "| gapdown cont:",round(sub[sub.dn].cont.mean(),2))
