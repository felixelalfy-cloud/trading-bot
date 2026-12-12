"""13 Dec 2026 (worker): FX month-end hedge-rebalancing flow. Foreign investors hedging US equity must SELL USD at month end
when US stocks rose that month (hedge grows) and BUY USD when stocks fell. Fixed in advance: last 3 trading days, sign from
SPY month-to-date return at the close of day -4. Trade UUP (dollar index ETF, 2007+) short if SPY MTD > 0, long if < 0.
Cost 0.03%/side. Periods 2008-15 / 2016-26."""
import yfinance as yf, pandas as pd, numpy as np
from lib import stats
px=yf.download(['UUP','SPY'],start='2007-03-01',auto_adjust=True,progress=False)['Close'].dropna()
r=px.pct_change().fillna(0); idx=r.index; ym=idx.to_period('M')
rk=pd.Series(1,index=idx).groupby(ym).cumsum(); n=pd.Series(1,index=idx).groupby(ym).transform('sum'); w=(n-rk)<3
prev_me=px['SPY'].groupby(ym).transform('first')/ (1+r['SPY'].groupby(ym).transform('first'))   # close before month start
mtd=px['SPY']/prev_me-1
sig=np.sign(mtd).where(w.shift(-0)&~w.shift(1,fill_value=False))   # decided on the first window day? use close of day -4:
d4=(n-rk)==3   # day -4 (close before the 3 window return days)
s=pd.Series(np.nan,index=idx); s[d4]=-np.sign(mtd[d4]); s=s.groupby(ym).ffill().shift(1)
pos=(s*w).fillna(0)
strat=pos*r['UUP']-pos.diff().abs().fillna(0)*0.0003
rows=[]
for per,(a,b) in {'08-15':('2008','2015'),'16-26':('2016','2026')}.items():
    x=r['UUP'][a:b]; ww=w[a:b]; up=(s[a:b]<0)&ww; dn=(s[a:b]>0)&ww
    rows.append(dict(per=per,**stats(strat[a:b]),uup_win_after_spy_up_bp=round(x[up].mean()*1e4,1),uup_win_after_spy_down_bp=round(x[dn].mean()*1e4,1),uup_other_bp=round(x[~ww].mean()*1e4,1),n_months=int((ww&~ww.shift(1,fill_value=False)).sum())))
R=pd.DataFrame(rows); print(R.to_string())
open('m3_fx_monthend.md','w').write('# FX month-end hedge flow on UUP (13 Dec 2026)\n\n'+R.to_markdown(index=False)+'\n')
