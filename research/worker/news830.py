"""9 Nov 2026: do TREND-A / TREND11 behave differently on 8:30 ET data days (CPI/PPI/NFP...)?
Data day detected from NQ 1-min: 08:30-08:35 volume >= 3x mean 08:00-08:25 volume. Shock = |08:25 close -> 09:25 close| / atr10."""
import pandas as pd, numpy as np
import trend as T
pre=pd.read_parquet('/home/claude/data/nq5_pre.parquet')
info={}
for d,g in pre.groupby(pre.index.date):
    t=list(g.index.strftime('%H:%M'))
    if '08:30' not in t or '08:25' not in t: continue
    base=g.volume[[x<'08:30' for x in t]].mean(); v830=g.volume.iloc[t.index('08:30')]
    c825=g.close.iloc[t.index('08:25')]; c=g.close.iloc[-1]
    j=g.iloc[t.index('08:30')]; info[d]=dict(vratio=v830/max(base,1), jump=abs(c-c825), r830=j.high-j.low)
I=pd.DataFrame(info).T
for nm,kw in [('TREND-A',dict(at='10:30',th=0.004,tgtR=2)),('TREND11',dict(at='11:00',th=0.0,tgtR=3))]:
    df=T.run(**kw).set_index('d').join(I,how='left'); df['data']=df.vratio>=3; df['shock']=df.jump/df.atr
    df['big']=df.data & (df.shock>=df.shock[df.data].quantile(0.67))
    print(f'\n== {nm} all n={len(df)} {df.R.mean():+.3f}R')
    for lab,m in [('no 8:30 data',~df.data),('8:30 data day',df.data),('data, small shock',df.data&~df.big),('data, big shock (top 1/3)',df.big)]:
        s=df[m]; yp=(s.groupby('y').R.mean()>0).sum(); h1=s[s.y<=2020].R.mean(); h2=s[s.y>=2021].R.mean()
        print(f'{lab:28s} n={len(s):4d} {s.R.mean():+.3f}R  win {(s.R>0).mean():.0%}  yrs+ {yp}/{s.y.nunique()}  15-20 {h1:+.3f} 21-25 {h2:+.3f}')
    # day of week of data days (Tue = CPI-ish, Fri = NFP-ish)
    s=df[df.data]; print('data days by weekday:', s.groupby(pd.to_datetime(s.index).dayofweek).R.agg(['count','mean']).round(3).to_dict('index'))
    df.to_pickle(f'/home/claude/work/{nm}_news.pkl')
print('\nshare of days flagged as 8:30 data days:', (I.vratio>=3).mean().round(3), 'n days', len(I))
