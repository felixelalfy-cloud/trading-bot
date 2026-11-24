"""24 Nov 2026 night: the 'PAPER gate' test the 23 Nov chat asked for. Exact tools/eval_signal.py rules on NQ:
ORB30  : 9:30-10:00 range; first 5-min bar 10:00-11:55 closing outside -> next bar open; stop = range middle (skip < 5 pts); target 2x; hold to 15:55.
TREND11: bar ending 11:00 closes above open AND VWAP -> long (below both -> short) at 11:00 open; stop 0.25 x ATR10 (avg daily range); target 3x; hold to 15:55.
         skipped if an ORB trade of the OPPOSITE side is still open (eval_signal: no TREND against open ORB).
Cost 1.2 NQ pts per trade (= $2.40/MNQ). Stop first if both in one bar. R per trade.
Data: NQ 5m RTH 2015-Jul 2025 (HF) + NQ=F 5m last 60 days (yfinance) = recent check."""
import pandas as pd, numpy as np, sys
COST=1.2
def load_hf():
    b=pd.read_parquet('/home/claude/data/nq5_rth.parquet'); b.columns=[c.lower() for c in b.columns]; return b
def load_yf():
    import yfinance as yf
    x=yf.download('NQ=F',period='60d',interval='5m',progress=False,auto_adjust=False)
    if hasattr(x.columns,'levels'): x.columns=[c[0] for c in x.columns]
    x.columns=[c.lower() for c in x.columns]; x.index=x.index.tz_convert('America/New_York')
    return x.between_time('09:30','15:55')
def walk(g,i,side,stop,tgt):
    for j in range(i,len(g)):
        if g.index[j].strftime('%H:%M')>='15:55': return g.open.iloc[j]
        lo,hi=g.low.iloc[j],g.high.iloc[j]
        if (side>0 and lo<=stop) or (side<0 and hi>=stop): return min(stop,g.open.iloc[j]) if side>0 else max(stop,g.open.iloc[j])
        if (side>0 and hi>=tgt) or (side<0 and lo<=tgt): return tgt
    return g.close.iloc[-1]
def run(b,minbars=70):
    days={d:g for d,g in b.groupby(b.index.date) if len(g)>=minbars}; D=sorted(days); rng={d:days[d].high.max()-days[d].low.min() for d in D}
    out=[]
    for k,d in enumerate(D):
        if k<10: continue
        g=days[d]; t=list(g.index.strftime('%H:%M'))
        if t[0]!='09:30' or '11:00' not in t: continue
        atr=np.mean([rng[p] for p in D[k-10:k]]); hi,lo=g.high.iloc[:6].max(),g.low.iloc[:6].min(); mid=(hi+lo)/2
        gap=np.sign(g.open.iloc[0]-days[D[k-1]].close.iloc[-1])
        orb=None
        for i in range(6,len(g)-1):
            if t[i]>='12:00': break
            c=g.close.iloc[i]
            if c>hi or c<lo:
                s=1 if c>hi else -1; e=g.open.iloc[i+1]; st=abs(e-mid)
                if st>=5 and np.sign(e-mid)==s:
                    x=walk(g,i+1,s,mid,e+s*2*st); R=(s*(x-e)-COST)/st
                    xr=walk(g,i+1,-s,e+s*st,e-s*2*st); Rr=(-s*(xr-e)-COST)/st
                    out.append(dict(day=d,setup='ORB30',side=s,R=R,Rrev=Rr,st=st,withgap=s==gap))
                    orb=(s,i+1)
                break
        i11=t.index('11:00'); seen=g.iloc[:i11]; tp=(seen.high+seen.low+seen.close)/3; vw=(tp*seen.volume).sum()/max(seen.volume.sum(),1)
        c=seen.close.iloc[-1]; o=g.open.iloc[0]
        s=1 if (c>o and c>vw) else (-1 if (c<o and c<vw) else 0)
        if s and not (orb and orb[0]==-s):
            e=g.open.iloc[i11]; st=0.25*atr; x=walk(g,i11,s,e-s*st,e+s*3*st); R=(s*(x-e)-COST)/st
            xr=walk(g,i11,-s,e+s*st,e-s*3*st); Rr=(-s*(xr-e)-COST)/st
            out.append(dict(day=d,setup='TREND11',side=s,R=R,Rrev=Rr,st=st,withgap=s==gap))
    return pd.DataFrame(out)
def rep(df,name):
    print(f'== {name}')
    for s,g in df.groupby('setup'):
        y=g.groupby(pd.to_datetime(g.day).dt.year).R.mean(); n=len(g); m=g.R.mean(); t=m/(g.R.std()/np.sqrt(n))
        half=len(y)//2
        print(f'{s}: n{n} avg {m:+.3f}R t{t:+.1f} yrs+ {int((y>0).sum())}/{len(y)} | with gap {g[g.withgap].R.mean():+.2f} (n{g.withgap.sum()}) against {g[~g.withgap].R.mean():+.2f}')
        if len(y)>3: print('   by year', ' '.join(f'{k%100}:{v:+.2f}' for k,v in y.items()))
        g2=g.copy(); g2['d']=pd.to_datetime(g2.day); last=g2[g2.d>=g2.d.max()-pd.Timedelta(days=30)]
        if len(y)<=3: print(f'   last ~20 trading days n{len(last)} {last.R.mean():+.2f}R; before {g2[g2.d<g2.d.max()-pd.Timedelta(days=30)].R.mean():+.2f}R')
    pd.DataFrame
if __name__=='__main__':
    h=run(load_hf()); rep(h,'NQ 2015-Jul 2025 (sanity)')
    hv=h.copy(); 
    f=run(load_yf(),minbars=75); rep(f,'NQ=F last 60 days (recent)')
    print(f.tail(12).to_string())
