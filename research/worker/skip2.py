import pickle,sys,numpy as np,pandas as pd; sys.path.insert(0,'/home/claude/work')
import trend; D=trend.D
T,vr=pickle.load(open('/home/claude/work/T.pkl','rb'))
a=pd.read_pickle('/home/claude/work/TREND-A.pkl'); b=pd.read_pickle('/home/claude/work/TREND11.pkl')
def mk(skipA=None, skipB=None):
    out={}
    for d,g in pd.concat([a.assign(k=0),b.assign(k=1)]).groupby('d'):
        L=[]
        for _,r in g.sort_values('k').iterrows():
            if r.k==0 and skipA and r.vr>=skipA: continue
            if r.k==1 and skipB and r.vr>=skipB: continue
            L.append(r.R)
        out[d]=L
    return out
def sim(T,starts,risk=750):
    p=0
    for s in starts:
        k=D.index(s); bal,hic,floor=50000,50000,48000
        for d in D[k:k+10]:
            for R in T.get(d,[])[:2]:
                r=min(risk,bal-floor-150)
                if r<50: break
                bal+=R*r
                if R<0: break
            if bal-50000>=3000: p+=1; break
            hic=max(hic,bal); floor=max(floor,min(hic-2000,50100))
    return round(p/len(starts),3)
st=[d for d in D[60:-10]]; hi=[d for d in st if vr[d]>=1.5]
for nm,TT in [('v2',mk()),('skipA vr>=1.5',mk(1.5)),('skipA vr>=1.4',mk(1.4)),('skipA+B vr>=1.5',mk(1.5,1.5))]:
    print(nm,'all',sim(TT,st),'hi-start',sim(TT,hi),'15-20',sim(TT,[d for d in st if d.year<=2020]),'21-25',sim(TT,[d for d in st if d.year>2020]))
