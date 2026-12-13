"""Macro-signal timing of gold and long bonds (13 Dec 2026, run G). FRED data (new for these assets):
gold: hold GLD when the 10y REAL yield (DFII10) fell over the last L months, else cash (BIL proxy = 0).
bonds: hold TLT when the 10y-2y slope (DGS10-DGS2) flattened over L months (bull flattener) / when 10y yield fell (yield momentum).
Monthly, signal known at month-end close, trade next month. Cost 0.03%/side per switch. Periods 2004-14 / 2015-26."""
import numpy as np, pandas as pd, yfinance as yf, io, urllib.request
def fred(i):
    try: return pd.read_csv(f'research/mission/fred_{i}.csv',index_col=0,parse_dates=True).iloc[:,0]
    except Exception:
        s=pd.read_csv(io.StringIO(urllib.request.urlopen(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={i}',timeout=30).read().decode()),index_col=0,parse_dates=True).iloc[:,0]
        return pd.to_numeric(s,errors='coerce')
real=pd.to_numeric(fred('DFII10'),errors='coerce').dropna()
d10=pd.to_numeric(fred('DGS10'),errors='coerce').dropna(); d2=pd.to_numeric(fred('DGS2'),errors='coerce').dropna()
px=yf.download(['GLD','TLT','SPY'],start='2004-01-01',progress=False,auto_adjust=True)['Close']
m=px.resample('ME').last(); r=m.pct_change()
me=lambda s: s.resample('ME').last()
sig_src={'real10':me(real),'slope':me(d10-d2),'y10':me(d10)}
out=['# Macro-signal timing of GLD / TLT (FRED), monthly, 13 Dec 2026 run G\n','Hold the asset next month when the signal says so, else cash (0). Cost 0.03%/side per switch. Sharpe annualised; diff t = timed minus buy&hold monthly.\n',
     '| asset | rule | L (m) | period | CAGR timed | Sharpe timed | Sharpe B&H | in-mkt % | diff t |','|---|---|---|---|---|---|---|---|---|']
tests=[('GLD','real yield fell','real10',-1),('TLT','slope flattened','slope',-1),('TLT','10y yield fell','y10',-1),('GLD','10y yield fell','y10',-1)]
for a,lab,src,sgn in tests:
    for L in (1,3,6):
        ch=sig_src[src].diff(L)
        pos=(ch*sgn>0).astype(float).reindex(r.index).shift(1)
        sw=pos.diff().abs().fillna(0)
        tr=pos*r[a]-sw*0.0003
        for lo,hi in [('2004-06','2014-12'),('2015-01','2026-12')]:
            t=tr[lo:hi].dropna(); b=r[a][lo:hi].reindex(t.index)
            dd=t-b; tt=dd.mean()/dd.std()*np.sqrt(len(dd))
            cagr=(1+t).prod()**(12/len(t))-1
            sh=t.mean()/t.std()*np.sqrt(12); shb=b.mean()/b.std()*np.sqrt(12)
            out.append(f'| {a} | {lab} | {L} | {lo[:4]}-{hi[:4]} | {cagr*100:.1f}% | {sh:.2f} | {shb:.2f} | {pos[lo:hi].mean()*100:.0f} | {tt:+.2f} |')
open('research/mission/m3_macro_signals.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
