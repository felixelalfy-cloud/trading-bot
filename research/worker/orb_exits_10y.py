"""23 Nov 2026: 10-yr SANITY CHECK of orb_exits_recent.py (NQ 5m RTH 2015-Jul 2025). Cap = 0.0615 x ATR10 (= 40 pts at ATR 650), min 0.015 ATR,
cost 1.2 pts, stop first on same bar. All days + high-vol quintile (ATR10/price top 20%)."""
import pandas as pd, numpy as np
b=pd.read_parquet('/home/claude/data/nq5_rth.parquet')
BY={d:g for d,g in b.groupby(b.index.date) if len(g)>=40}; D=sorted(BY)
rng={d:BY[d].high.max()-BY[d].low.min() for d in D}
V={'3R hold 15:55':(3,'15:55',0,0),'3R exit 11:30':(3,'11:30',0,0),'2R hold':(2,'15:55',0,0),'4R hold':(4,'15:55',0,0),'4R exit 11:30':(4,'11:30',0,0),
   'no tgt hold':(None,'15:55',0,0),'no tgt exit 11:30':(None,'11:30',0,0),'3R BE@1R hold':(3,'15:55',1,0),'bot trail 4R hold':(4,'15:55',1,1)}
rows=[]
for i,d in enumerate(D):
    if i<10: continue
    g=BY[d]; atr=np.mean([rng[p] for p in D[i-10:i]]); atrp=atr/g.open.iloc[0]
    t=g.index.strftime('%H:%M'); o=g[t<'10:00']; hi,lo=o.high.max(),o.low.min(); a=g[t>='10:00']
    half=len(g)<70
    for k in range(len(a)-1):
        if a.index[k].strftime('%H:%M')>='11:30': break
        c=a.close.iloc[k]; s=1 if c>hi else (-1 if c<lo else 0)
        if not s: continue
        e=a.open.iloc[k+1]; st=max(min(abs(e-(lo if s>0 else hi)),0.0615*atr),0.015*atr)
        H=a.high.values[k+1:]; L=a.low.values[k+1:]; O=a.open.values[k+1:]; T=a.index[k+1:].strftime('%H:%M')
        out=dict(d=d,y=d.year,atrp=atrp)
        for name,(tR,et,be,tr) in V.items():
            if half: et=min(et,'12:55')
            stop=e-s*st; tg=None if tR is None else e+s*tR*st; ex=None; best=0
            for j in range(len(O)):
                if T[j]>=et: ex=O[j]; break
                if (s>0 and L[j]<=stop) or (s<0 and H[j]>=stop): ex=stop; break
                if tg is not None and ((s>0 and H[j]>=tg) or (s<0 and L[j]<=tg)): ex=tg; break
                best=max(best,((H[j]-e) if s>0 else (e-L[j]))/st)
                if be and best>=1: stop=max(stop,e) if s>0 else min(stop,e)
                if tr and best>=1.5:
                    ns=e+s*(best-1)*st; stop=max(stop,ns) if s>0 else min(stop,ns)
            if ex is None: ex=a.close.iloc[-1]
            out[name]=(s*(ex-e)-1.2)/st
        rows.append(out); break
R=pd.DataFrame(rows); q=R.atrp.quantile(0.8)
for lab,m in [('ALL',R.atrp>0),('HIGH VOL q5',R.atrp>=q)]:
    S=R[m]; print(f'--- {lab} n={len(S)}')
    for k in V:
        s=S[k]; yrs=S.groupby('y')[k].mean(); dif=s-S['3R hold 15:55']
        print(f"{k:18s} avg {s.mean():+.3f}R  15-20 {S[S.y<=2020][k].mean():+.3f} 21-25 {S[S.y>=2021][k].mean():+.3f}  yrs+ {(yrs>0).sum()}/{len(yrs)}  worst1% {s.quantile(.01):+.2f}  best5% {s[s>=s.quantile(.95)].mean():+.2f}  vs3Rhold {dif.mean():+.3f} t{dif.mean()/dif.std()*np.sqrt(len(dif)):+.1f}")
