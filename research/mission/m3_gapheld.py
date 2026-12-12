"""Price-only PEAD proxy back to 2005: big 'news gap' up (open >= 3% above prev close, volume >= 2x 20d avg) that HELD (close > open).
Buy at that day's close, hold 20 trading days, measure return minus SPY. Universe = the 65 large caps of earnings_dataset.csv
(warning: chosen in 2026 -> survivorship bias; compare against the same stocks' all-days baseline to strip most of it)."""
import sys, pandas as pd, numpy as np, yfinance as yf
tick=open('/tmp/tick.txt').read().split()
px=yf.download(tick+['SPY'],start='2004-01-01',auto_adjust=True,progress=False)
O,C,V=px['Open'],px['Close'],px['Volume']; spy=C['SPY']
H=20; fwd=C.shift(-H)/C-1; spyf=spy.shift(-H)/spy-1; ex=fwd.sub(spyf,axis=0)
gap=O/C.shift(1)-1; vr=V/V.rolling(20).mean().shift(1)
ev=(gap>=0.03)&(vr>=2)&(C>O)
base=ex[tick].stack(); evs=ex[tick][ev[tick]].stack()
def st(x): x=x.dropna(); return dict(n=len(x),mean_pct=round(x.mean()*100,2),t=round(x.mean()/x.std()*len(x)**.5,2),win=round((x>0).mean()*100))
rows=[]
for per,a,b in [('2005-2012','2005','2012'),('2013-2019','2013','2019'),('2020-2026','2020','2026')]:
    sel=lambda s: s[(s.index.get_level_values(0)>=a)&(s.index.get_level_values(0)<=b+'-12-31')]
    e,bb=sel(evs),sel(base)
    rows.append(dict(period=per,**{'event_'+k:v for k,v in st(e).items()},base_mean_pct=round(bb.mean()*100,2),edge_vs_base_pct=round((e.mean()-bb.mean())*100,2)))
print(pd.DataFrame(rows).to_markdown(index=False))
# non-overlapping clustered t: average event excess by month
e=evs.copy(); m=e.groupby(e.index.get_level_values(0).to_period('M')).mean()-base.groupby(base.index.get_level_values(0).to_period('M')).mean().reindex(e.groupby(e.index.get_level_values(0).to_period('M')).mean().index)
print(f"\nmonth-clustered edge: months {len(m.dropna())}, mean {m.mean()*100:.2f}%, t {m.mean()/m.std()*len(m.dropna())**.5:.2f}")
