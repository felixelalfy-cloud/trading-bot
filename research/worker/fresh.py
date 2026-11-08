import yfinance as yf, pandas as pd, numpy as np
x=yf.download('NQ=F',period='60d',interval='5m',progress=False,auto_adjust=False)
x.columns=[c[0].lower() for c in x.columns]; x.index=x.index.tz_convert('America/New_York')
b=x.between_time('09:30','15:55')
days={d:g for d,g in b.groupby(b.index.date) if len(g)>=70}; D=sorted(days); rng={d:days[d].high.max()-days[d].low.min() for d in D}
print('days',len(D),D[0],D[-1]); atr=np.mean([rng[d] for d in D[-10:]]); print('ATR10 %.0f -> stop 0.25xATR = %.0f pts -> MNQ at $750: %d (per ct %.0f$)'%(atr,0.25*atr,750//(0.25*atr*2+2.4),0.25*atr*2+2.4))
print('last 10 ranges',[round(rng[d]) for d in D[-10:]])
def vw(g):
    tp=(g.high+g.low+g.close)/3; v=g.volume.replace(0,1); return (tp*v).cumsum()/v.cumsum()
for nm,at,th,tR in [('TREND-A','10:30',0.004,2),('TREND11','11:00',0.0,3)]:
    R=[]
    for k,d in enumerate(D):
        if k<10: continue
        g=days[d]; t=list(g.index.strftime('%H:%M'))
        if at not in t: continue
        i=t.index(at); a=np.mean([rng[p] for p in D[k-10:k]]); o=g.open.iloc[0]; c=g.close.iloc[i-1]; v=vw(g.iloc[:i]).iloc[-1]; mv=c/o-1
        side=1 if (mv>=th and c>v and (th==0 and c>o or th>0)) else (-1 if (mv<=-th and c<v and (th==0 and c<o or th>0)) else 0)
        if not side: continue
        e=g.open.iloc[i]; s=0.25*a; st=e-side*s; tg=e+side*tR*s; ex=None
        for j in range(i,len(g)):
            bb=g.iloc[j]
            if (side>0 and bb.low<=st) or (side<0 and bb.high>=st): ex=st; break
            if (side>0 and bb.high>=tg) or (side<0 and bb.low<=tg): ex=tg; break
        if ex is None: ex=g.close.iloc[-1]
        R.append((d,side,round((side*(ex-e)-1.5)/s,2)))
    r=[q[2] for q in R]; print(nm,'n',len(r),'meanR %.3f'%np.mean(r),'win%% %.0f'%(100*np.mean([q>0 for q in r])), R[-6:])
