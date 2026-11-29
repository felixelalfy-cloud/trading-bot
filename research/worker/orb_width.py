"""29 Nov 2026 night: does the WIDTH of the 9:30-10:00 opening range change Felix's ORB 30 result?
Same engine as orb_cond.py (10-yr NQ 5m): entry = first 5-min close outside the range before 11:30, next bar open; stop = other side,
capped at 40 pts scaled to vol (0.0615 x ATR10), min 0.015 ATR; 3R target; hold to 15:55; cost 1.2 pts.
Width = range / ATR10. Also: does the cap bind (range > cap -> stop sits inside the range)? Recent check: NQ=F 5m last 60d with fixed 40-pt cap.
Question: should he skip narrow or wide ranges? Rule changes only if 10-yr AND recent agree and both halves agree."""
import pandas as pd, numpy as np, sys
COST=1.2
def run(BY, capf, minf, label):
    D=sorted(BY); rng={d:BY[d].high.max()-BY[d].low.min() for d in D}; rows=[]
    for i,d in enumerate(D):
        if i<10: continue
        g=BY[d]; atr=np.mean([rng[p] for p in D[i-10:i]]); endt='12:55' if len(g)<70 else '15:55'
        t=g.index.strftime('%H:%M'); o=g[t<'10:00']; hi,lo=o.high.max(),o.low.min(); a=g[t>='10:00']
        cap=capf(atr); mn=minf(atr)
        for k in range(len(a)-1):
            if a.index[k].strftime('%H:%M')>='11:30': break
            c=a.close.iloc[k]; s=1 if c>hi else (-1 if c<lo else 0)
            if not s: continue
            e=a.open.iloc[k+1]; st=max(min(abs(e-(lo if s>0 else hi)),cap),mn); stop=e-s*st; tg=e+s*3*st; ex=None
            for ts,cb in a.iloc[k+1:].iterrows():
                if ts.strftime('%H:%M')>=endt: ex=cb.open; break
                if (s>0 and cb.low<=stop) or (s<0 and cb.high>=stop): ex=stop; break
                if (s>0 and cb.high>=tg) or (s<0 and cb.low<=tg): ex=tg; break
            if ex is None: ex=a.close.iloc[-1]
            rows.append(dict(d=d,yr=d.year,R=(s*(ex-e)-COST)/st,w=(hi-lo)/atr,wpts=hi-lo,cap=cap,atrp=atr/g.open.iloc[0]*100,bind=(hi-lo)>cap,
                             t=a.index[k+1].strftime('%H:%M'))); break
    R=pd.DataFrame(rows); print(f'\n== {label}: {len(R)} trades, {D[0]}..{D[-1]}, avg {R.R.mean():+.3f}R')
    return R
def show(R,m,lab,split):
    r=R[m].R
    if len(r)<3: print(f'  {lab:30s} n {len(r)}'); return
    a=R[m&split].R.mean(); b=R[m&~split].R.mean()
    print(f'  {lab:30s} n {len(r):4d} avg {r.mean():+.3f}R t {r.mean()/r.std()*np.sqrt(len(r)):+.1f} win {(r>0).mean():.0%} sum {r.sum():+6.1f} | halves {a:+.3f} / {b:+.3f}')

b=pd.read_parquet('/home/claude/data/nq5_rth.parquet')
BY={d:g for d,g in b.groupby(b.index.date) if len(g)>=40}
R=run(BY, lambda atr:0.0615*atr, lambda atr:0.015*atr, '10-yr NQ 2015-Jul 2025 (cap 0.0615 ATR)')
R['q']=pd.qcut(R.w,5,labels=False); hv=R.atrp>=R.atrp.quantile(0.8); sp=R.yr<=2020
print('  width quintile edges (range/ATR10):', np.round(R.w.quantile([.2,.4,.6,.8]).values,3))
for q in range(5): show(R,R.q==q,f'all, width q{q+1}',sp)
show(R,~R.bind,'all, range <= cap (stop=range)',sp); show(R,R.bind,'all, range > cap (capped)',sp)
print('  -- high vol (ATR% top 20%, like now):')
R['qh']=-1; R.loc[hv,'qh']=pd.qcut(R[hv].w,5,labels=False)
for q in range(5): show(R,hv&(R.qh==q),f'hv, width q{q+1}',sp)
show(R,hv&~R.bind,'hv, range <= cap',sp); show(R,hv&R.bind,'hv, range > cap',sp)
for th in [0.08,0.10,0.12,0.15,0.20]: show(R,hv&(R.w<th),f'hv, width < {th}',sp); show(R,hv&(R.w>=th),f'hv, width >= {th}',sp)
for th in [1.5,2,3]: show(R,hv&(R.wpts>th*R.cap),f'hv, range > {th}x cap',sp)
print('  -- entry time (hv):')
for lo_,hi_ in [('10:00','10:15'),('10:15','10:45'),('10:45','11:30')]: show(R,hv&(R.t>=lo_)&(R.t<hi_),f'hv, entry {lo_}-{hi_}',sp)

import yfinance as yf
x=yf.download('NQ=F',period='60d',interval='5m',progress=False,auto_adjust=False)
x.columns=[c[0].lower() for c in x.columns]; x.index=x.index.tz_convert('America/New_York')
r=x.between_time('09:30','15:55'); BY2={d:g for d,g in r.groupby(r.index.date) if len(g)>=40}
Q=run(BY2, lambda atr:40.0, lambda atr:10.0, 'RECENT NQ=F last 60d (fixed 40-pt cap, his rule)')
mid=sorted(Q.d)[len(Q)//2]; sp2=Q.d<mid
print('  median range pts', round(Q.wpts.median()), ' median width', round(Q.w.median(),3), ' cap binds on', f'{Q.bind.mean():.0%}')
for th in [0.08,0.10,0.12,0.15,0.20]: show(Q,Q.w<th,f'recent, width < {th}',sp2); show(Q,Q.w>=th,f'recent, width >= {th}',sp2)
for th in [80,120,160,200]: show(Q,Q.wpts<th,f'recent, range < {th} pts',sp2); show(Q,Q.wpts>=th,f'recent, range >= {th} pts',sp2)
for lo_,hi_ in [('10:00','10:15'),('10:15','10:45'),('10:45','11:30')]: show(Q,(Q.t>=lo_)&(Q.t<hi_),f'recent, entry {lo_}-{hi_}',sp2)
Q.to_csv('/home/claude/trading-bot/research/worker/orb_width_recent.csv',index=False)
