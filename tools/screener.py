import json, sys, yfinance as yf, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
U="AAPL MSFT NVDA AMZN GOOGL META AVGO TSLA COST NFLX AMD PLTR ADBE CSCO QCOM INTC MU AMAT LRCX KLAC TXN ORCL CRM NOW INTU IBM PANW CRWD SNOW SHOP UBER ABNB PYPL COIN MSTR HOOD SMCI ARM ASML TSM DELL ANET MRVL ON JPM BAC WFC GS MS C V MA AXP BRK-B UNH LLY JNJ PFE MRK ABBV AMGN GILD ISRG XOM CVX COP OXY BA CAT DE GE HON LMT RTX UPS FDX DIS WMT TGT HD LOW NKE SBUX MCD KO PEP PG T VZ TMUS F GM RIVN LULU DKNG RBLX SOFI NIO BABA PDD SPY QQQ IWM".split()
extra=[t.upper() for t in sys.argv[1].split(',')] if len(sys.argv)>1 and sys.argv[1] else []
U=list(dict.fromkeys(U+extra))
d=yf.download(U,period='5d',interval='5m',group_by='ticker',progress=False,threads=True)
dd=yf.download(U,period='3mo',interval='1d',group_by='ticker',progress=False,threads=True)
rows=[]
for t in U:
    try:
        x=d[t].dropna(); x.index=x.index.tz_convert('America/New_York'); day=x.index[-1].date(); today=x[x.index.date==day]
        D=dd[t].dropna(); prev=D[D.index.date<day]
        pc=prev.Close.iloc[-1]; last=today.Close.iloc[-1]; op=today.Open.iloc[0]
        tp=(today.High+today.Low+today.Close)/3; vwap=(tp*today.Volume).sum()/max(today.Volume.sum(),1)
        n=len(today); pv=[g.Volume.iloc[:n].sum() for k,g in x[x.index.date<day].groupby(x[x.index.date<day].index.date)]
        rvol=today.Volume.sum()/np.mean(pv) if pv and np.mean(pv)>0 else np.nan
        last1h=(last/today.Close.iloc[-13]-1)*100 if n>13 else np.nan
        hi20=prev.High.iloc[-20:].max(); lo20=prev.Low.iloc[-20:].min()
        atr=(prev.High-prev.Low).iloc[-14:].mean()
        rows.append(dict(t=t,price=round(last,2),chg=round((last/pc-1)*100,2),gap=round((op/pc-1)*100,2),last1h=round(last1h,2),rvol=round(rvol,2),vwap=round(vwap,2),vs_vwap=round((last/vwap-1)*100,2),day_hi=round(today.High.max(),2),day_lo=round(today.Low.min(),2),open=round(op,2),pdh=round(prev.High.iloc[-1],2),pdl=round(prev.Low.iloc[-1],2),pdc=round(pc,2),hi20=round(hi20,2),lo20=round(lo20,2),atr14=round(atr,2),new20hi=bool(last>hi20),new20lo=bool(last<lo20),day=str(day),time=x.index[-1].strftime('%H:%M')))
    except Exception as e: pass
df=pd.DataFrame(rows)
df['score']=df.chg.abs()*np.clip(df.rvol.fillna(1),0.5,4)+df.last1h.abs().fillna(0)
flag=df[(df.chg.abs()>=3)|((df.rvol>=2)&(df.chg.abs()>=1.5))|(df.last1h.abs()>=1.5)|df.new20hi|df.new20lo]
held=df[df.t.isin(extra)]
print(json.dumps(dict(scanned=len(df),as_of=df.time.max()+' NY '+df.day.max(),index=df[df.t.isin(['SPY','QQQ','IWM'])].drop(columns=['score']).to_dict('records'),flagged=flag.sort_values('score',ascending=False).head(12).drop(columns=['score']).to_dict('records'),held=held.drop(columns=['score']).to_dict('records')),indent=1))
