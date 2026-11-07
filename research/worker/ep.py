import pickle,sys,pandas as pd; sys.path.insert(0,'/home/claude/work')
import trend; D=trend.D
T,vr=pickle.load(open('/home/claude/work/T.pkl','rb'))
def one(s,risk=750):
    k=D.index(s); bal,hic,floor=50000,50000,48000; log=[]
    for n,d in enumerate(D[k:k+10]):
        for R in T.get(d,[])[:2]:
            r=min(risk,bal-floor-150)
            if r<50: break
            bal+=R*r; log.append(round(R,1))
            if R<0: break
        if bal-50000>=3000: return 'PASS day %d'%(n+1),log
        hic=max(hic,bal); floor=max(floor,min(hic-2000,50100))
    return 'timeout %+.0f'%(bal-50000),log
ds=sorted(d for d,v in vr.items() if v>=1.5); cl=[];prev=None
for d in ds:
    if prev is None or (d-prev).days>20: cl.append(d)
    prev=d
p=0
for c in cl:
    s=D[D.index(c)+2]; r,l=one(s); p+=r.startswith('PASS'); print(s,r,l)
print('pass',p,'/',len(cl))
