"""23 Nov 2026 night: EXITS for Felix's real ORB 30 rule on RECENT data (NQ=F 5m, yfinance, last ~60 days).
Entry: first 5-min close outside the 9:30-10:00 range before 11:30 NY, enter next bar open; stop = other side of range, capped 40 pts (min 10);
cost 1.2 pts. Same-bar stop+target -> stop first (conservative). Variants: target 2/3/4R/none, time exit 11:30 (= 17:30 Berlin, his window end)
vs 12:30 vs 15:55, breakeven at +1R, bot trail (BE 1R, trail 1R from 1.5R, 4R)."""
import yfinance as yf, pandas as pd, numpy as np, itertools
x=yf.download('NQ=F',period='60d',interval='5m',progress=False,auto_adjust=False)
x.columns=[c[0].lower() for c in x.columns]; x.index=x.index.tz_convert('America/New_York')
r=x.between_time('09:30','15:55'); BY={d:g for d,g in r.groupby(r.index.date) if len(g)>=40}; D=sorted(BY)
def sim(g,tgtR,endt,be=False,trail=False):
    t=g.index.strftime('%H:%M'); o=g[t<'10:00']; hi,lo=o.high.max(),o.low.min(); a=g[t>='10:00']
    if len(g)<70: endt=min(endt,'12:55')
    for k in range(len(a)-1):
        if a.index[k].strftime('%H:%M')>='11:30': return None
        c=a.close.iloc[k]; s=1 if c>hi else (-1 if c<lo else 0)
        if not s: continue
        e=a.open.iloc[k+1]; st=max(min(abs(e-(lo if s>0 else hi)),40),10); stop=e-s*st
        tg=None if tgtR is None else e+s*tgtR*st; ex=None; best=0
        for ts,cb in a.iloc[k+1:].iterrows():
            if ts.strftime('%H:%M')>=endt: ex=cb.open; break
            if (s>0 and cb.low<=stop) or (s<0 and cb.high>=stop): ex=stop; break
            if tg is not None and ((s>0 and cb.high>=tg) or (s<0 and cb.low<=tg)): ex=tg; break
            fav=(cb.high-e) if s>0 else (e-cb.low); best=max(best,fav/st)
            if be and best>=1: stop=e if s>0 else e; stop=max(stop,e) if s>0 else min(stop,e)
            if trail and best>=1.5:
                ns=e+s*(best-1)*st; stop=max(stop,ns) if s>0 else min(stop,ns)
        if ex is None: ex=a.close.iloc[-1]
        return dict(side=s,R=(s*(ex-e)-1.2)/st,st=st,ts=a.index[k+1])
    return None
V={'3R hold 15:55 (scorer)':(3,'15:55',0,0),'3R exit 11:30':(3,'11:30',0,0),'3R exit 12:30':(3,'12:30',0,0),
   '2R exit 11:30':(2,'11:30',0,0),'2R hold 15:55':(2,'15:55',0,0),'4R exit 11:30':(4,'11:30',0,0),'4R hold 15:55':(4,'15:55',0,0),
   'no tgt exit 11:30':(None,'11:30',0,0),'no tgt hold 15:55':(None,'15:55',0,0),
   '3R +BE@1R exit 11:30':(3,'11:30',1,0),'3R +BE@1R hold':(3,'15:55',1,0),'bot trail 4R exit 11:30':(4,'11:30',1,1),'bot trail 4R hold':(4,'15:55',1,1)}
res={}
for name,(tR,et,be,tr) in V.items():
    rows=[]
    for d in D:
        q=sim(BY[d],tR,et,be,tr)
        if q: q['d']=d; rows.append(q)
    res[name]=pd.DataFrame(rows).set_index('d').R
base=res['3R hold 15:55 (scorer)']; n=len(base); half=sorted(base.index)[len(base)//2]
print(f'days {len(D)} {D[0]}..{D[-1]}  trades {n}  split at {half}')
print(f"{'variant':26s} n   avgR  sumR  first  second  win%  worst5  best5  vs base(se)")
for k,s in res.items():
    s=s.reindex(base.index); dif=s-base
    print(f"{k:26s} {len(s):3d} {s.mean():+.2f} {s.sum():+6.1f} {s[s.index<half].sum():+6.1f} {s[s.index>=half].sum():+6.1f} {100*(s>0).mean():4.0f} {s.nsmallest(5).sum():+6.1f} {s.nlargest(5).sum():+6.1f}  {dif.mean():+.2f}({dif.std()/np.sqrt(len(dif)):.2f})")
pd.DataFrame(res).to_csv('/home/claude/trading-bot/research/worker/orb_exits_recent.csv')
