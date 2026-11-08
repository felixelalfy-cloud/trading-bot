from t2 import *
A=run('10:30',0.004,0.25,2); B=run('11:00',0.0,0.25,3)
m=A.merge(B,on='d',suffixes=('A','B'))
ov=m[m.xtA>'10:55']
print('days both',len(m),'TREND-A still open at 11:00',len(ov),'of which opposite side',(ov.sideA!=ov.sideB).sum(), 'same',(ov.sideA==ov.sideB).sum())
print('TREND11 R when TREND-A traded same day: %.3f n=%d; when not: %.3f'%(B[B.d.isin(A.d)].R.mean(),B.d.isin(A.d).sum(),B[~B.d.isin(A.d)].R.mean()))
print('TREND11 R same side as A %.3f, opposite %.3f'%(m[m.sideA==m.sideB].RB.mean(),m[m.sideA!=m.sideB].RB.mean()))
starts=D[60:-10]
print('v2 A+B',sim(comb(A,B),starts))
print('A only',sim(comb(A),starts))
for sd in range(5):
    Br=run('11:00',0.0,0.25,3,mode='rand',seed=sd)
    print('A + B random dir seed',sd,sim(comb(A,Br),starts))
# B only when A didnt trade, else skip
B2=B[~B.d.isin(A.d)]
print('A + B only if no A',sim(comb(A,B2),starts))
B3=B[~B.d.isin(ov[ov.sideA!=ov.sideB].d)]
print('A + B skip opposite overlap',sim(comb(A,B3),starts))
