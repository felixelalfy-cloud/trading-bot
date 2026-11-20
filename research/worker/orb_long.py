"""20 Nov 2026 night: ORB 30 (Felix's eval setup) on NQ 2015-Jul 2025 as a SANITY CHECK of the recent-data filters (research/orb1119).
Stop cap scaled to vol: today's 40-pt cap at ATR10 ~650 = 0.0615 x ATR10 (min 0.015 x ATR). Target 3R. Entry: first 5-min close outside the
9:30-10:00 range, before 11:30, fill next bar open. Cost 1.2 pts/trade (1 tick slip each side + fees). R per trade.
Filters: gap with/against, VWAP side, 8:30 data day (08:30-08:35 1-min volume >= 3x 07:00-08:29 mean), ATR% regime (today ~2.4%)."""
import pandas as pd, numpy as np, glob
b=pd.read_parquet('/home/claude/data/nq5_rth.parquet')
fs=sorted(glob.glob('/home/claude/data/NQ_*.parquet'))
x=pd.concat([pd.read_parquet(f) for f in fs]).drop_duplicates('timestamp').set_index('timestamp').sort_index()
x.index=x.index.tz_localize('UTC').tz_convert('America/New_York')
pre=x.between_time('07:00','08:29').volume; v830=x.between_time('08:30','08:34').volume
pm=pre.groupby(pre.index.date).mean(); p8=v830.groupby(v830.index.date).mean()
data_day=(p8/pm>=3).to_dict()
BY={d:g for d,g in b.groupby(b.index.date) if len(g)>=70}; DAYS=sorted(BY)
rng={d:BY[d].high.max()-BY[d].low.min() for d in DAYS}
COST=1.2; rows=[]
for i,d in enumerate(DAYS):
    if i<10: continue
    g=BY[d]; atr=np.mean([rng[p] for p in DAYS[i-10:i]]); prev=BY[DAYS[i-1]]
    gap=(g.open.iloc[0]/prev.close.iloc[-1]-1)*100
    t=g.index.strftime('%H:%M'); orb=g[t<'10:00']; hi,lo=orb.high.max(),orb.low.min(); aft=g[t>='10:00']
    for k in range(len(aft)-1):
        if aft.index[k].strftime('%H:%M')>='11:30': break
        c=aft.close.iloc[k]; side=1 if c>hi else (-1 if c<lo else 0)
        if not side: continue
        seen=g[g.index<=aft.index[k]]; tp=(seen.high+seen.low+seen.close)/3; vw=(tp*seen.volume).sum()/max(seen.volume.sum(),1)
        e=aft.open.iloc[k+1]; res={}
        for nm,cap in [('cap',0.0615*atr),('nocap',1e9),('cap2x',0.123*atr)]:
            st=max(min(abs(e-(lo if side>0 else hi)),cap),0.015*atr); stop=e-side*st; tg=e+side*3*st; ex=None
            for ts,cb in aft.iloc[k+1:].iterrows():
                if ts.strftime('%H:%M')>='15:55': ex=cb.open; break
                if (side>0 and cb.low<=stop) or (side<0 and cb.high>=stop): ex=stop; break
                if (side>0 and cb.high>=tg) or (side<0 and cb.low<=tg): ex=tg; break
            if ex is None: ex=aft.close.iloc[-1]
            res[nm]=(side*(ex-e)-COST)/st
        rows.append(dict(d=d,yr=d.year,side=side,gapw=np.sign(gap)==side,gap=gap,vw=(c>vw)==(side>0),data=data_day.get(d,False),
                         atrp=atr/g.open.iloc[0]*100,**res)); break
R=pd.DataFrame(rows); R['q']=pd.qcut(R.atrp,5,labels=False)
def s(m,col='cap'):
    r=R[m][col]; yrs=R[m].groupby('yr')[col].mean()
    a=R[m&(R.yr<=2020)][col].mean(); bb=R[m&(R.yr>=2021)][col].mean()
    return f"n {len(r):4d} avg {r.mean():+.3f}R t {r.mean()/r.std()*np.sqrt(len(r)):+.1f}  yrs+ {(yrs>0).sum()}/{len(yrs)}  15-20 {a:+.3f} 21-25 {bb:+.3f}"
al=R.yr>0
for col in ['cap','cap2x','nocap']:
    print('\n== stop',col)
    print('all          ',s(al,col)); print('gap with     ',s(R.gapw,col)); print('gap against  ',s(~R.gapw,col))
    print('VWAP agrees  ',s(R.vw,col)); print('VWAP against ',s(~R.vw,col))
    print('8:30 data day',s(R.data,col)); print('no data day  ',s(~R.data,col))
    for q in range(5): print(f'ATR% q{q} ({R[R.q==q].atrp.min():.2f}-{R[R.q==q].atrp.max():.2f})',s(R.q==q,col))
    print('top ATR% + gap with',s((R.q==4)&R.gapw,col)); print('top ATR% + gap against',s((R.q==4)&~R.gapw,col))
print('\nshare VWAP agrees',R.vw.mean().round(3),' data days',R.data.mean().round(3))
