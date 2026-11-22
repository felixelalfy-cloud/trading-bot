"""Recent check of orb_cond.py: NQ=F 5m last 60 days (yfinance), same rule, fixed 40-pt cap. Split by prev-day return."""
import yfinance as yf, pandas as pd, numpy as np
x=yf.download('NQ=F',period='60d',interval='5m',progress=False,auto_adjust=False)
x.columns=[c[0].lower() for c in x.columns]; x.index=x.index.tz_convert('America/New_York')
r=x.between_time('09:30','15:55'); BY={d:g for d,g in r.groupby(r.index.date) if len(g)>=40}; D=sorted(BY)
cl={d:BY[d].close.iloc[-1] for d in D}; rows=[]
for i,d in enumerate(D):
    if i<1: continue
    g=BY[d]; r1=(cl[D[i-1]]/(cl[D[i-2]] if i>=2 else np.nan)-1)*100
    t=g.index.strftime('%H:%M'); o=g[t<'10:00']; hi,lo=o.high.max(),o.low.min(); a=g[t>='10:00']
    for k in range(len(a)-1):
        if a.index[k].strftime('%H:%M')>='11:30': break
        c=a.close.iloc[k]; s=1 if c>hi else (-1 if c<lo else 0)
        if not s: continue
        e=a.open.iloc[k+1]; st=min(abs(e-(lo if s>0 else hi)),40); st=max(st,10); stop=e-s*st; tg=e+s*3*st; ex=None
        for ts,cb in a.iloc[k+1:].iterrows():
            if ts.strftime('%H:%M')>='15:55': ex=cb.open; break
            if (s>0 and cb.low<=stop) or (s<0 and cb.high>=stop): ex=stop; break
            if (s>0 and cb.high>=tg) or (s<0 and cb.low<=tg): ex=tg; break
        if ex is None: ex=a.close.iloc[-1]
        rows.append(dict(d=d,side=s,R=(s*(ex-e)-1.2)/st,r1=r1,rng=g.high.max()-g.low.min())); break
R=pd.DataFrame(rows)
print(R.to_string(index=False))
for lab,m in [('all',R.R==R.R),('prev<=-1.5%',R.r1<=-1.5),('prev<=-1%',R.r1<=-1),('prev>-1%',R.r1>-1),('prev>=+1%',R.r1>=1)]:
    rr=R[m].R; print(f'{lab:12s} n {len(rr):3d} avg {rr.mean():+.2f}R sum {rr.sum():+.1f}R')
