import sys; sys.path.insert(0,'/home/claude/trading-bot/research/worker'); sys.path.insert(0,'/home/claude/work')
import pandas as pd, numpy as np
from q3 import simreal
from t2 import D
A,B,FA,FB=pd.read_pickle('/home/claude/work/chop.pkl')
A=A.reset_index().rename(columns={'index':'d'}); B=B.reset_index().rename(columns={'index':'d'})
starts=D[60:-10]; e=[d for d in starts if d.year<=2020]; l=[d for d in starts if d.year>2020]
f=lambda p:'%.3f/%.3f'%(float(p[0]),float(p[1]))
def show(nm,a,b):
    yrA=a.groupby('y').R.mean(); yrB=b.groupby('y').R.mean()
    print('%-40s A n%4d %+.3f (%d/11) B n%4d %+.3f (%d/11) | pass all %s 15-20 %s 21-25 %s'%(nm,len(a),a.R.mean(),(yrA>0).sum(),len(b),b.R.mean(),(yrB>0).sum(),
          f(simreal(a,b,starts)),f(simreal(a,b,e)),f(simreal(a,b,l))))
show('v2 baseline',A,B)
for ta in [0,0.3,0.36,0.42]:
    for tb in [0,0.2,0.27,0.33,0.4]:
        show(f'erA>={ta} erB>={tb}',A[A.er>=ta],B[B.er>=tb])
print('gap filters')
show('B only with gap',A,B[B.gap_with>0])
show('A,B only with gap',A[A.gap_with>0],B[B.gap_with>0])
show('erB>=.27 + B with gap',A,B[(B.er>=0.27)&(B.gap_with>0)])
show('erA>=.3,erB>=.27, B gap',A[A.er>=0.3],B[(B.er>=0.27)&(B.gap_with>0)])
