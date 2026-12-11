"""11 Dec 2026 night: his ORB 30 rule is 0/10 since 20 Nov with the fixed 40-pt stop; on the last 50 days an 80-pt cap is +0.57R.
Question (his view = recent first, long history as check): is a WIDER, vol-scaled stop cap better in HIGH-VOL regimes like now?
Engine = orb_long.py (first 5-min close outside 9:30-10:00 range before 11:30, next open, 3R, exit 15:55, cost 1.2 pts).
Caps as a fraction of ATR10 (mean RTH range of prior 10 days): 0.0615 (=40 pts @ ATR 650), 0.09, 0.123 (=80 pts), 0.18. R at fixed $ risk.
Part A: NQ 2015-Jul 2025 all days and ATR% top quintile (ATR10/price). Part B: NQ=F last 60 days (yfinance) with the same scaled caps."""
import pandas as pd, numpy as np, sys
KS=[0.0615,0.09,0.123,0.18]; COST=1.2
def run(BY, DAYS, atr_of):
    rows=[]
    for i,d in enumerate(DAYS):
        atr=atr_of(i)
        if atr is None: continue
        g=BY[d]; t=g.index.strftime('%H:%M'); orb=g[t<'10:00']; hi,lo=orb.high.max(),orb.low.min(); aft=g[t>='10:00']
        endt='15:55' if len(g)>=70 else '12:55'
        for k in range(len(aft)-1):
            if aft.index[k].strftime('%H:%M')>='11:30': break
            c=aft.close.iloc[k]; s=1 if c>hi else (-1 if c<lo else 0)
            if not s: continue
            e=aft.open.iloc[k+1]; r={'d':d,'atrp':atr/e}
            for kk in KS:
                st=max(min(abs(e-(lo if s>0 else hi)),kk*atr),0.015*atr); stop=e-s*st; tg=e+s*3*st; ex=None
                for ts,cb in aft.iloc[k+1:].iterrows():
                    if ts.strftime('%H:%M')>=endt: ex=cb.open; break
                    if (s>0 and cb.low<=stop) or (s<0 and cb.high>=stop): ex=stop; break
                    if (s>0 and cb.high>=tg) or (s<0 and cb.low<=tg): ex=tg; break
                if ex is None: ex=aft.close.iloc[-1]
                r[kk]=(s*(ex-e)-COST)/st
            rows.append(r); break
    return pd.DataFrame(rows)
def show(df,label):
    out=[]
    for kk in KS:
        x=df[kk]; yrs=df.groupby(pd.to_datetime(df.d).dt.year)[kk].mean()
        h=len(df)//2
        out.append(f'  k {kk:<6} n {len(x):4d} avg {x.mean():+.3f}R t {x.mean()/x.std()*np.sqrt(len(x)):+.2f} halves {df[kk][:h].mean():+.2f}/{df[kk][h:].mean():+.2f} yrs+ {(yrs>0).sum()}/{len(yrs)} worst10d {df[kk].rolling(10).sum().min():+.1f}')
    print(label); print('\n'.join(out))
if 'B' not in sys.argv:
    b=pd.read_parquet('/home/claude/data/nq5_rth.parquet')
    BY={d:g for d,g in b.groupby(b.index.date) if len(g)>=70}; D=sorted(BY)
    rng={d:BY[d].high.max()-BY[d].low.min() for d in D}
    df=run(BY,D,lambda i: None if i<10 else np.mean([rng[p] for p in D[i-10:i]]))
    q=df.atrp.quantile(0.8); print('ATR% q80',round(q*100,2))
    show(df,'A all 2015-25'); show(df[df.atrp>=q],'A ATR% top quintile'); show(df[df.atrp>=df.atrp.quantile(0.9)],'A ATR% top decile')
    df.to_csv('/home/claude/data/orb_cap_10y.csv',index=False)
else:
    import yfinance as yf
    x=yf.download('NQ=F',period='60d',interval='5m',progress=False,auto_adjust=False)
    x.columns=[c[0].lower() for c in x.columns]; x.index=x.index.tz_convert('America/New_York')
    r=x.between_time('09:30','15:55'); BY={d:g for d,g in r.groupby(r.index.date) if len(g)>=40}; D=sorted(BY)
    rng={d:BY[d].high.max()-BY[d].low.min() for d in D}
    df=run(BY,D,lambda i: None if i<10 else np.mean([rng[p] for p in D[i-10:i]]))
    print('ATR% now',round(df.atrp.iloc[-1]*100,2),'ATR pts',round(df.atrp.iloc[-1]*BY[D[-1]].close.iloc[-1]))
    show(df,f'B recent {D[10]}..{D[-1]}'); show(df.tail(15),'B last 15 trades'); print(df.tail(12).round(2).to_string())
