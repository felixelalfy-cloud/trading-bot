import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
h=pd.read_pickle("h2y.pkl"); dd=pd.read_pickle("d4y.pkl")
U=[t for t in h.columns.get_level_values(0).unique() if t!="QQQ"]
C=0.03
q=h["QQQ"].dropna(); q.index=q.index.tz_convert("America/New_York")
qD=dd["QQQ"].dropna(); qc=qD.Close; s50=qc.rolling(50).mean(); s20=qc.rolling(20).mean()
qD.index=pd.to_datetime(qD.index).date
reg50={d:bool(c>s) for d,c,s in zip(qD.index,qc.shift(1).values,s50.shift(1).values) if s==s}
reg20={d:bool(c>s) for d,c,s in zip(qD.index,qc.shift(1).values,s20.shift(1).values) if s==s}
DEC={"early":1,"mid":3,"late":5}   # number of completed hourly bars seen (09:30.., ) -> enter at next bar open
rows=[]
for t in U:
    x=h[t].dropna()
    if x.empty: continue
    x.index=x.index.tz_convert("America/New_York")
    D=dd[t].dropna(); D.index=pd.to_datetime(D.index).date
    Dc=D.Close; Datr=(D.High-D.Low).rolling(14).mean()
    for day,g in x.groupby(x.index.date):
        if len(g)<7 or day not in D.index: continue
        i=list(D.index).index(day)
        if i<15: continue
        pc=Dc.iloc[i-1]; atr=Datr.iloc[i-1]; qd=q[q.index.date==day]
        if len(qd)<7: continue
        for dec,n in DEC.items():
            seen=g.iloc[:n]; after=g.iloc[n:]; last=seen.Close.iloc[-1]
            if last<10 or after.empty: continue
            tp=(seen.High+seen.Low+seen.Close)/3; vw=(tp*seen.Volume).sum()/max(seen.Volume.sum(),1)
            rs=(last/pc-1)*100-(qd.Close.iloc[n-1]/qd.Open.iloc[0]-1)*100
            if not (rs<=-3 and last<vw): continue
            e=after.Open.iloc[0]; sd=0.5*atr; stop=e+sd; tgt=e-2*sd; ex=None
            for ts,b in after.iterrows():
                if ts.strftime("%H:%M")>="15:30": ex=b.Open; break
                if b.High>=stop: ex=stop; break
                if b.Low<=tgt: ex=tgt; break
            if ex is None: ex=after.Close.iloc[-1]
            R=(-(ex/e-1)*100-2*C)/(sd/e*100)
            rows.append(dict(t=t,day=day,dec=dec,R=R,up50=reg50.get(day),up20=reg20.get(day)))
r=pd.DataFrame(rows); r.to_pickle("bt2y.pkl")
r["yr"]=[str(d)[:7] for d in r.day]
r["half"]=["H1" if str(d)<"2025-06-01" else "H2" for d in r.day]
def rep(s,l): print(f"{l:34s} n={len(s):5d} avg={s.R.mean():+.3f}  H1 {s[s.half=='H1'].R.mean():+.3f}({(s.half=='H1').sum()})  H2 {s[s.half=='H2'].R.mean():+.3f}({(s.half=='H2').sum()})")
for dec in DEC:
    s=r[r.dec==dec]; rep(s,f"weak_S {dec} all"); rep(s[s.up50==False],f"weak_S {dec} QQQ<50d"); rep(s[s.up50==True],f"weak_S {dec} QQQ>50d"); rep(s[s.up20==False],f"weak_S {dec} QQQ<20d"); rep(s[s.up20==True],f"weak_S {dec} QQQ>20d")
