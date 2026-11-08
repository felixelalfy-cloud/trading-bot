import pandas as pd, numpy as np
D=pd.read_parquet('/home/claude/data/daily.parquet'); D=D[D.index>=D.index[60]]
cost=1.5/D.c  # NQ pts per round trip as return fraction
def rep(name, ret, mask=None):
    r=ret.copy()
    if mask is not None: r=r[mask]
    r=r.dropna(); r=r[r!=0]
    if len(r)<50: print(f'{name:55s} n={len(r)} too few'); return
    y=r.groupby(r.index.year).mean(); a=r[r.index.year<=2020]; b=r[r.index.year>2020]
    t=r.mean()/r.std()*np.sqrt(len(r))
    print(f'{name:55s} n={len(r):4d} mean {1e4*r.mean():6.2f}bp t={t:5.2f} yrs+ {(y>0).sum():2d}/{len(y)} 15-20 {1e4*a.mean():6.2f} 21-25 {1e4*b.mean():6.2f}')
    return r
out={}
# T1 intraday momentum (Gao et al): sign(first leg) -> trade last 30 min
for start in ['1000','1030']:
  for last in ['1530','1500']:
    s=np.sign(D['p'+start]/D.pc-1); ret=s*(D.p1559/D['p'+last]-1)-cost
    out[f'T1_{start}_{last}']=rep(f'T1 mom: sign(pc->{start}) trade {last}->1559',ret)
s=np.sign(D.p1530/D.pc-1); rep('T1b sign(pc->1530) trade 1530->1559',s*(D.p1559/D.p1530-1)-cost)
s=np.sign(D.p1530/D.p1000-1); rep('T1c sign(1000->1530) trade 1530->1559',s*(D.p1559/D.p1530-1)-cost)
# T2 overnight long
on=(D.o/D.pc-1)-cost; rep('T2 overnight long 1600->0930',on)
rep('T2b intraday long 0930->1559',(D.c/D.o-1)-cost)
# T3 afternoon trend at 13:30/14:00
for at in ['1330','1400']:
  for th in [0.003,0.006]:
    mv=D['p'+at]/D.o-1; vw=D['vw'+at]; p=D['p'+at]
    s=np.where((mv>=th)&(p>vw),1,np.where((mv<=-th)&(p<vw),-1,0))
    rep(f'T3 trend at {at} th {th} hold->1559',pd.Series(s,index=D.index)*(D.p1559/p-1)-cost*(s!=0))
# T4 lunch reversal: fade 1000->1200 move, hold 1200->1400
s=-np.sign(D.p1200/D.p1000-1); rep('T4 fade 1000-1200, hold 1200->1400',s*(D.p1400/D.p1200-1)-cost)
# T5 gap fade first 30m
g=D.o/D.pc-1; s=np.where(g.abs()>0.003,-np.sign(g),0); rep('T5 gap fade |gap|>0.3% 0930->1000',pd.Series(s,index=D.index)*(D.p1000/D.o-1)-cost*(s!=0))
# T6 opening drive: sign(0930->1000) hold 1000->1559
s=np.sign(D.p1000/D.o-1); rep('T6 open drive sign(0930-1000) hold 1000->1559',s*(D.p1559/D.p1000-1)-cost)
# T7 after down day buy open hold close (daily mean reversion)
pr=D.pc/D.pc.shift(1)-1
for th in [-0.01,-0.02]:
    rep(f'T7 after day <= {th}: long open->close',(D.c/D.o-1)-cost, pr<=th)
    rep(f'T7b after day <= {th}: long close->next open (overnight)',(D.o/D.pc-1)-cost, pr<=th)
# T8 day of week intraday long
for dw in range(5): rep(f'T8 weekday {dw} long open->close',(D.c/D.o-1)-cost, D.index.dayofweek==dw)
# T9 turn of month (last day + first 3) intraday long
dom=D.index.to_series().groupby([D.index.year,D.index.month]).rank(); last=D.index.to_series().groupby([D.index.year,D.index.month]).rank(ascending=False)
tom=(dom<=3)|(last<=1); rep('T9 turn-of-month long open->close',(D.c/D.o-1)-cost,tom)
rep('T9b turn-of-month long overnight',(D.o/D.pc-1)-cost,tom)
