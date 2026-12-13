"""Option D's equity half = vol-managed (target / 21d vol, max 1x, monthly). Check on fully unseen 1927-1974 (Ken French market,
daily vol). Target 10% (market proxy for the live 15% on QQQ). Compare Sharpe / CAGR / maxDD with buy & hold, per era."""
import pandas as pd, numpy as np, io
E='/tmp/claude-0/ext/'
def ffread(f,n):
    t=open(E+f).read().split('\n'); s=[i for i,l in enumerate(t) if l.startswith(',')][0]; L=[t[s]]
    for l in t[s+1:]:
        k=l.split(',')[0].strip()
        if k.isdigit() and len(k)==n: L.append(l)
        elif len(L)>1: break
    d=pd.read_csv(io.StringIO('\n'.join(L)),index_col=0)/100; d.index=pd.to_datetime(d.index.astype(str),format='%Y%m%d' if n==8 else '%Y%m'); return d
fd=ffread('F-F_Research_Data_Factors_daily.csv',8); md=fd['Mkt-RF']+fd.RF
vol=(md.rolling(21).std()*np.sqrt(252)).resample('ME').last()
fm=ffread('F-F_Research_Data_Factors.csv',6); fm.index=fm.index+pd.offsets.MonthEnd(0)
df=pd.DataFrame(dict(m=fm['Mkt-RF']+fm.RF,rf=fm.RF,v=vol.shift(1))).dropna()
q=(0.10/df.v).clip(upper=1); vm=q*df.m+(1-q)*df.rf
def st(x,r):
    ex=x-r; eq=(1+x).cumprod(); return f'{((1+x).prod()**(12/len(x))-1)*100:.1f} / {ex.mean()/ex.std()*np.sqrt(12):.2f} / {(eq/eq.cummax()-1).min()*100:.0f}'
L=['# Vol-managed equity (option D half) on 1927-1974 (CAGR % / Sharpe / maxDD %)','','| period | vol-managed | buy & hold | avg exposure |','|---|---|---|---|']
for a,b in [('1927','1945'),('1946','1974'),('1975','2004'),('2005','2026')]:
    s=df.loc[a:b].index; L.append(f'| {a}-{b} | {st(vm.loc[s],df.rf.loc[s])} | {st(df.m.loc[s],df.rf.loc[s])} | {q.loc[s].mean():.2f} |')
open('research/mission/m7_volman_1927.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
