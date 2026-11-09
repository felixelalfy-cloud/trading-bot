import sys; sys.path.insert(0,'/home/claude/trading-bot/research/worker'); sys.path.insert(0,'/home/claude/work')
from t2 import run, D
from q3 import simreal, A0, B0
starts=D[60:-10]; e=[d for d in starts if d.year<=2020]; l=[d for d in starts if d.year>2020]
f=lambda p:(round(float(p[0]),3),round(float(p[1]),3))
print('v2 base', f(simreal(A0,B0,starts)), f(simreal(A0,B0,e)), f(simreal(A0,B0,l)))
for at,th,tg in [('10:00',0.003,3),('10:00',0.003,2),('10:00',0.004,2),('09:55',0.003,3),('10:00',0.002,3)]:
    A=run(at,th,0.25,tg)
    print(at,th,tg,'+B11', f(simreal(A,B0,starts)), f(simreal(A,B0,e)), f(simreal(A,B0,l)))
import numpy as np
for sd in range(3):
    Ar=run('10:00',0.003,0.25,3,mode='rand',seed=sd); Br=run('11:00',0.0,0.25,3,mode='rand',seed=sd+9)
    print('rand',sd,f(simreal(Ar,Br,starts)))
