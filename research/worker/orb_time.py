"""29 Nov follow-up to orb_width.py: early breaks (entry 10:00-10:15) looked negative in 10-yr high vol and recent 60d.
Test: entry-time bins on all days + per year; variant 'ignore breaks before T, take first close outside the range at/after T' vs base."""
import pandas as pd, numpy as np, yfinance as yf
COST=1.2
def run(BY,capf,minf,T):
    D=sorted(BY); rng={d:BY[d].high.max()-BY[d].low.min() for d in D}; rows=[]
    for i,d in enumerate(D):
        if i<10: continue
        g=BY[d]; atr=np.mean([rng[p] for p in D[i-10:i]]); endt='12:55' if len(g)<70 else '15:55'
        t=g.index.strftime('%H:%M'); o=g[t<'10:00']; hi,lo=o.high.max(),o.low.min(); a=g[t>='10:00']
        for k in range(len(a)-1):
            tk=a.index[k].strftime('%H:%M')
            if tk>='11:30': break
            c=a.close.iloc[k]; s=1 if c>hi else (-1 if c<lo else 0)
            if not s or a.index[k+1].strftime('%H:%M')<T: continue
            e=a.open.iloc[k+1]; st=max(min(abs(e-(lo if s>0 else hi)),capf(atr)),minf(atr)); stop=e-s*st; tg=e+s*3*st; ex=None
            for ts,cb in a.iloc[k+1:].iterrows():
                if ts.strftime('%H:%M')>=endt: ex=cb.open; break
                if (s>0 and cb.low<=stop) or (s<0 and cb.high>=stop): ex=stop; break
                if (s>0 and cb.high>=tg) or (s<0 and cb.low<=tg): ex=tg; break
            if ex is None: ex=a.close.iloc[-1]
            rows.append(dict(d=d,yr=d.year,R=(s*(ex-e)-COST)/st,t=a.index[k+1].strftime('%H:%M'),atrp=atr/g.open.iloc[0]*100)); break
    return pd.DataFrame(rows).set_index('d')
b=pd.read_parquet('/home/claude/data/nq5_rth.parquet'); BY={d:g for d,g in b.groupby(b.index.date) if len(g)>=40}
x=yf.download('NQ=F',period='60d',interval='5m',progress=False,auto_adjust=False); x.columns=[c[0].lower() for c in x.columns]
x.index=x.index.tz_convert('America/New_York'); r=x.between_time('09:30','15:55'); BY2={d:g for d,g in r.groupby(r.index.date) if len(g)>=40}
base=run(BY,lambda a:0.0615*a,lambda a:0.015*a,'00:00'); hvcut=base.atrp.quantile(0.8)
print('10-yr base by entry bin (all days | high vol):')
for lo_,hi_ in [('10:00','10:05'),('10:05','10:10'),('10:10','10:15'),('10:15','10:30'),('10:30','10:45'),('10:45','11:30')]:
    m=(base.t>=lo_)&(base.t<hi_); h=m&(base.atrp>=hvcut)
    print(f'  {lo_}-{hi_}: all n{m.sum():4d} {base[m].R.mean():+.3f}R | hv n{h.sum():3d} {base[h].R.mean():+.3f}R')
early=base.t<'10:15'; print('  early (<10:15) by year, all days:', ' '.join(f"{y}:{base[early&(base.yr==y)].R.mean():+.2f}" for y in range(2015,2026)))
print('  late (>=10:15) by year, all days:', ' '.join(f"{y}:{base[~early&(base.yr==y)].R.mean():+.2f}" for y in range(2015,2026)))
print('\nVariant: ignore breaks before T (take first break after T)')
rb=run(BY2,lambda a:40.0,lambda a:10.0,'00:00')
for T in ['10:00','10:10','10:15','10:20','10:30']:
    v=run(BY,lambda a:0.0615*a,lambda a:0.015*a,T); hv=v.atrp>=hvcut; vr=run(BY2,lambda a:40.0,lambda a:10.0,T)
    md=sorted(vr.index)[len(vr)//2]
    print(f'  T {T}: 10y all n{len(v)} {v.R.mean():+.3f}R sum {v.R.sum():+.0f} (15-20 {v[v.yr<=2020].R.mean():+.3f} 21-25 {v[v.yr>=2021].R.mean():+.3f}) '
          f'| hv n{hv.sum()} {v[hv].R.mean():+.3f}R sum {v[hv].R.sum():+.0f} (15-20 {v[hv&(v.yr<=2020)].R.mean():+.3f} 21-25 {v[hv&(v.yr>=2021)].R.mean():+.3f}) '
          f'| recent n{len(vr)} {vr.R.mean():+.3f}R sum {vr.R.sum():+.1f} halves {vr[vr.index<md].R.sum():+.1f}/{vr[vr.index>=md].R.sum():+.1f} worst5 {vr.R.nsmallest(5).sum():+.1f}')
