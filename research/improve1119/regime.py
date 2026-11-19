import pandas as pd, yfinance as yf, warnings; warnings.filterwarnings("ignore")
r=pd.read_pickle("bt.pkl"); r=r[(r.k==0.5)&(r["mode"]=="bot")]
qd=yf.download("QQQ",period="8mo",interval="1d",progress=False,auto_adjust=True)
qd.columns=[c[0] if isinstance(c,tuple) else c for c in qd.columns]
c=qd.Close; s20=c.rolling(20).mean(); s50=c.rolling(50).mean()
up20={d.date(): bool(c.loc[:d].iloc[-2] > s20.loc[:d].iloc[-2]) for d in c.index[60:]}
up50={d.date(): bool(c.loc[:d].iloc[-2] > s50.loc[:d].iloc[-2]) for d in c.index[60:]}
r["up20"]=r.day.map(up20); r["up50"]=r.day.map(up50)
days=sorted(r.day.unique()); t1,t2=days[len(days)//3],days[2*len(days)//3]
r["third"]=[1 if d<t1 else (2 if d<t2 else 3) for d in r.day]
def rep(s,l): print(f"{l:44s} n={len(s):4d} avg={s.R.mean():+.3f} thirds "+" ".join(f"{s[s.third==k].R.mean():+.3f}({(s.third==k).sum()})" for k in (1,2,3)))
for setup in ("weak_S","strong_L","fade_S","buyweak_L"):
    s=r[(r.setup==setup)&(r.dec!="1452")]
    rep(s,f"{setup} 0952+1152 all")
    rep(s[s.up20==False],f"{setup} QQQ below 20d")
    rep(s[s.up20==True],f"{setup} QQQ above 20d")
    rep(s[s.up50==False],f"{setup} QQQ below 50d")
    rep(s[s.up50==True],f"{setup} QQQ above 50d")
print(pd.Series(up20).value_counts())
