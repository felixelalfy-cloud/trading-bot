"""4 Dec 2026 night: STOP WIDTH for Felix's ORB 30 on RECENT data (NQ=F 5m, last ~60 days), split by gap side.
Same engine as orb_exits_recent.py (first 5-min close outside 9:30-10:00 range before 11:30 NY, enter next open, 3R target, hold to 15:55,
cost 1.2 pts, stop first on same bar). Stop variants: cap 40 (his rule), cap 80, cap 120, half range (mid), full range (no cap).
R is per unit of risk, so with fixed $ risk per trade R = $ / risk. 10-yr sanity numbers are in orb_long.py notes (20 Nov)."""
import yfinance as yf, pandas as pd, numpy as np
x=yf.download('NQ=F',period='60d',interval='5m',progress=False,auto_adjust=False)
x.columns=[c[0].lower() for c in x.columns]; x.index=x.index.tz_convert('America/New_York')
r=x.between_time('09:30','15:55'); BY={d:g for d,g in r.groupby(r.index.date) if len(g)>=40}; D=sorted(BY)
pc={}  # prior RTH close for gap
prev=None
for d in D:
    pc[d]=prev; prev=BY[d].close.iloc[-1]
def sim(g,d,mode):
    t=g.index.strftime('%H:%M'); o=g[t<'10:00']; hi,lo=o.high.max(),o.low.min(); a=g[t>='10:00']
    endt='15:55' if len(g)>=70 else '12:55'
    gap=0 if pc[d] is None else (o.open.iloc[0]/pc[d]-1)
    for k in range(len(a)-1):
        if a.index[k].strftime('%H:%M')>='11:30': return None
        c=a.close.iloc[k]; s=1 if c>hi else (-1 if c<lo else 0)
        if not s: continue
        e=a.open.iloc[k+1]; full=abs(e-(lo if s>0 else hi))
        if mode=='mid': st=abs(e-(hi+lo)/2)
        elif mode=='full': st=full
        else: st=min(full,mode)
        st=max(st,10); stop=e-s*st; tg=e+s*3*st; ex=None
        for ts,cb in a.iloc[k+1:].iterrows():
            if ts.strftime('%H:%M')>=endt: ex=cb.open; break
            if (s>0 and cb.low<=stop) or (s<0 and cb.high>=stop): ex=stop; break
            if (s>0 and cb.high>=tg) or (s<0 and cb.low<=tg): ex=tg; break
        if ex is None: ex=a.close.iloc[-1]
        w='with' if gap*s>0 else 'against'
        return dict(R=(s*(ex-e)-1.2)/st,st=st,side=w)
    return None
print(f'days {len(D)} {D[0]}..{D[-1]}')
half=D[len(D)//2]; last20=D[-20]
for m in [40,80,120,'mid','full']:
    rows=[]
    for d in D:
        q=sim(BY[d],d,m)
        if q: q['d']=d; rows.append(q)
    f=pd.DataFrame(rows).set_index('d')
    def s(z): return f"{len(z):3d} {z.R.mean():+.2f} {z.R.sum():+6.1f}"
    print(f"stop {str(m):5s} | all {s(f)} | 1st {f[f.index<half].R.sum():+5.1f} 2nd {f[f.index>=half].R.sum():+5.1f} | last20d {s(f[f.index>=last20])} "
          f"| with {s(f[f.side=='with'])} | against {s(f[f.side=='against'])} | med stop {f.st.median():.0f} | win {100*(f.R>0).mean():.0f}% worst-streak "
          f"{max((len(list(g)) for k,g in __import__('itertools').groupby(f.R<0) if k), default=0)}")
