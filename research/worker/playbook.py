import sys; sys.path.insert(0,'/home/claude/work')
import pandas as pd, numpy as np
from trend import days, D, cl, rng
A,B,FA,FB=pd.read_pickle('chop.pkl')
Av=A[A.vx<=2]; Bv=B[B.vx<=4]
rows=[]
for k,d in enumerate(D):
    if k<60: continue
    g=days[d]; o=g.open.iloc[0]; atr=np.mean([rng[p] for p in D[k-10:k]])
    a=Av.R.get(d,np.nan); b=Bv.R.get(d,np.nan)
    if not np.isnan(a) and a<0: b=np.nan  # done after first loss (approx: B blocked if A lost)
    rows.append(dict(d=d,gap=(o/cl[D[k-1]]-1),a=a,b=b,o2c=g.close.iloc[-1]/o-1))
S=pd.DataFrame(rows)
S['gapb']=pd.cut(S.gap,[-1,-0.01,-0.003,0.003,0.01,1],labels=['down >1%','down 0.3-1%','flat ±0.3%','up 0.3-1%','up >1%'])
S['tot']=S.a.fillna(0)+S.b.fillna(0)
t=S.groupby('gapb',observed=True).agg(days=('d','size'),A_signal=('a',lambda z:100*z.notna().mean()),A_win=('a',lambda z:100*(z>0).sum()/max(z.notna().sum(),1)),A_R=('a','mean'),
    B_signal=('b',lambda z:100*z.notna().mean()),B_R=('b','mean'),day_R=('tot','mean'),loss_day=('tot',lambda z:100*(z<-0.5).mean()),win_day=('tot',lambda z:100*(z>0.5).mean()))
t['day_$']=(t.day_R*750).round(0)
print(t.round(2).to_string())
# given TREND-A taken: distribution
a=S[S.a.notna()]; print('\nWhen TREND-A triggers (v3s): n',len(a),'win %.0f%%'%(100*(a.a>0).mean()),'avg %+.2fR = $%+.0f'%(a.a.mean(),750*a.a.mean()))
nb=S[S.a.isna()&S.b.notna()]; print('No TREND-A but TREND11 triggers: n',len(nb),'win %.0f%%'%(100*(nb.b>0).mean()),'avg %+.2fR'%nb.b.mean())
print('No trade at all: %.0f%% of days'%(100*(S.a.isna()&S.b.isna()).mean()))
