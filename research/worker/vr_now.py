import yfinance as yf, numpy as np, pandas as pd
x=yf.download("NQ=F",period="60d",interval="5m",progress=False,auto_adjust=False); x.columns=[c[0] for c in x.columns]
x.index=x.index.tz_convert("America/New_York"); r=x.between_time("09:30","15:55")
days={d:g for d,g in r.groupby(r.index.date) if len(g)>=70}; D=sorted(days)
rng=pd.Series({d:days[d].High.max()-days[d].Low.min() for d in D}); cl=pd.Series({d:days[d].Close.iloc[-1] for d in D})
print(rng.tail(12).round(0).to_dict())
a10=rng.iloc[-10:].mean(); a_all=rng.mean(); print('n days',len(D),'atr10 %.0f  atr(all~58d) %.0f  vr %.2f'%(a10,a_all,a10/a_all))
print('ret last days',(cl.pct_change()*100).tail(6).round(2).to_dict())
print('stop 0.25*atr10 = %.0f pts -> MNQ at $750: %d'%(0.25*a10, 750//(0.25*a10*2+2.4)))
