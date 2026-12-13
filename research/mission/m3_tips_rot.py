"""TIPS vs nominal Treasuries by inflation-breakeven momentum (new data: FRED T10YIE). Rule fixed in advance: at month-end, if the
10y breakeven rose over the last 3 months -> hold TIP next month, else IEF. Compare to 50/50 TIP/IEF and to each alone.
2004-14 / 2015-26. Monthly, cost 0.03%/side per switch."""
import pandas as pd, numpy as np, urllib.request, io, yfinance as yf
raw=urllib.request.urlopen('https://fred.stlouisfed.org/graph/fredgraph.csv?id=T10YIE',timeout=30).read().decode()
be=pd.to_numeric(pd.read_csv(io.StringIO(raw),index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna().resample('ME').last()
p=yf.download(['TIP','IEF'],start='2003-12-01',auto_adjust=True,progress=False)['Close'].resample('ME').last().pct_change()
sig=(be.diff(3)>0).shift(1).reindex(p.index)
df=p.join(sig.rename('s')).dropna()
sw=df.s.astype(int).diff().abs().fillna(0)
rot=np.where(df.s,df.TIP,df.IEF)-sw*0.0006
R=pd.DataFrame(dict(rule=rot,mix=0.5*df.TIP+0.5*df.IEF,TIP=df.TIP,IEF=df.IEF),index=df.index)
L=['# TIPS vs nominal by 3m breakeven change (FRED T10YIE)','','| period | rule CAGR/Sharpe | 50-50 | TIP | IEF | rule - 50/50 %/yr | t |','|---|---|---|---|---|---|---|']
f=lambda x:f'{((1+x).prod()**(12/len(x))-1)*100:.1f} / {x.mean()/x.std()*np.sqrt(12):.2f}'
for a,b in [('2004','2014'),('2015','2026')]:
    s=R.loc[a:b]; d=s.rule-s.mix
    L.append(f'| {a}-{b} | {f(s.rule)} | {f(s.mix)} | {f(s.TIP)} | {f(s.IEF)} | {d.mean()*1200:+.2f} | {d.mean()/d.std()*np.sqrt(len(d)):.2f} |')
open('research/mission/m3_tips_rot.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
