import json, numpy as np, pandas as pd
from engine import *
best=json.load(open("best_params.json")); p=best["VWAPREV"]
rows=[]
for d in DAYS:
    s=sig_vwaprev(d,p)
    g=BY[d]; atr=prior_atr(d)
    # trendiness: close vs 11:30 price relative to ATR, in the direction away from VWAP at 11:30
    pre=g[g.index.strftime("%H:%M")<"11:30"]; 
    if atr is None or len(pre)<5: continue
    last=pre.Close.iloc[-1]; vw=vwap(pre).iloc[-1]; away=np.sign(last-vw)
    cont=away*(g.Close.iloc[-1]-last)/atr   # >0 = kept running away from VWAP (bad for reversion)
    r=dict(day=d,month="Oct" if d.month==10 else ("Nov" if d.month==11 else "Aug-Sep"),cont=cont,
           range_atr=(g.High.max()-g.Low.min())/atr, open_to_close=abs(g.Close.iloc[-1]-g.Open.iloc[0])/(g.High.max()-g.Low.min()))
    if s: tr=play(d,s); r.update(R=(tr["pts"]-FEE/PT)/tr["stop_pts"],why=tr["why"])
    rows.append(r)
X=pd.DataFrame(rows)
print(X.groupby("month").agg(days=("day","count"),kept_running=("cont",lambda c:(c>0).mean()),trend_day_share=("open_to_close",lambda v:(v>0.6).mean()),
      vwaprev_trades=("R","count"),avg_R=("R","mean"),win=("R",lambda r:(r.dropna()>0).mean()),stopped=("why",lambda w:(w=="stop").mean())).round(2))
X.to_csv("vwaprev_days.csv",index=False)
