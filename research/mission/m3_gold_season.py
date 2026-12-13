"""Gold calendar-month seasonality (often claimed: strong Jan/Aug-Sep from jewelry demand). Gold monthly average prices
(github datasets/gold-prices) 1975-2000 vs 2001-2026: is the month profile stable? Pre-registered trade: long gold only in the
3 best months of the earlier half; measure in the later half vs always-long."""
import pandas as pd, numpy as np
g=pd.read_csv('/tmp/claude-0/ext/gold_monthly.csv'); g.index=pd.to_datetime(g.Date); r=g.Price.pct_change().loc['1975':]
A=r.loc['1975':'2000']; B=r.loc['2001':'2026']
pa=A.groupby(A.index.month).mean()*100; pb=B.groupby(B.index.month).mean()*100
ta=A.groupby(A.index.month).apply(lambda x:x.mean()/x.std()*np.sqrt(len(x))); tb=B.groupby(B.index.month).apply(lambda x:x.mean()/x.std()*np.sqrt(len(x)))
L=['# Gold calendar-month seasonality (monthly averages)','','| month | 1975-2000 % | t | 2001-2026 % | t |','|---|---|---|---|---|']
for m in range(1,13): L.append(f'| {m} | {pa[m]:+.2f} | {ta[m]:.2f} | {pb[m]:+.2f} | {tb[m]:.2f} |')
top=pa.nlargest(3).index.tolist(); sel=B[B.index.month.isin(top)]; oth=B[~B.index.month.isin(top)]
d=sel.mean()-oth.mean(); t=d/np.sqrt(sel.var()/len(sel)+oth.var()/len(oth))
L+=['',f'Profile correlation between halves: {pa.corr(pb):.2f}. Best 3 months of 1975-2000: {top}; in 2001-26 they average {sel.mean()*100:+.2f}%/month vs {oth.mean()*100:+.2f}% other months (diff t {t:.2f}).']
open('research/mission/m3_gold_season.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
