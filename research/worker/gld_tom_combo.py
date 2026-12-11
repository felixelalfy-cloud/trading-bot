import numpy as np, pandas as pd, yfinance as yf
SLIP=0.0003; E=["QQQ","SMH","XLK"]
raw=yf.download(E+["GLD"],start="2014-01-01",auto_adjust=True,progress=False)
def mrd(s):
    c,h,l=raw["Close"][s].dropna(),raw["High"][s].dropna(),raw["Low"][s].dropna()
    ibs=((c-l)/(h-l).replace(0,np.nan)).fillna(0.5); d=c.diff()
    up=d.clip(lower=0).ewm(alpha=0.5).mean(); dn=(-d.clip(upper=0)).ewm(alpha=0.5).mean()
    rsi=100-100/(1+up/dn.replace(0,np.nan)); sma=c.rolling(200).mean()
    pos=np.zeros(len(c)); held=0
    for i in range(len(c)):
        if held:
            held+=1
            if ibs.iloc[i]>0.7 or rsi.iloc[i]>70 or held>1: held=0
        if not held and (ibs.iloc[i]<0.3 or (rsi.iloc[i]<20 and c.iloc[i]>sma.iloc[i])): held=1
        pos[i]=1.0 if held else 0
    p=pd.Series(pos,index=c.index)
    return c.pct_change().fillna(0)*p.shift(1).fillna(0)-p.diff().abs().fillna(0)*SLIP
def tom(s,pre=1,post=3):
    c=raw["Close"][s].dropna(); idx=c.index; mon=pd.Series([d.month for d in idx],index=idx)
    last=(mon!=mon.shift(-1)).values; pos=np.zeros(len(c))
    for i in np.where(last)[0]:
        a,b=i-pre+1,i+post
        if b<len(c): pos[a:b]=1   # held from close a to close b
    p=pd.Series(pos,index=idx)
    return c.pct_change().fillna(0)*p.shift(1).fillna(0)-p.diff().abs().fillna(0)*SLIP
M=pd.concat([mrd(s) for s in E],axis=1).mean(axis=1); T=tom("GLD")
df=pd.concat([M,T],axis=1).fillna(0); df.columns=["M","T"]; df=df[df.index>="2016-01-01"]
def st(r,lab):
    eq=(1+r).cumprod(); y=len(r)/252
    sh=r.mean()/r.std()*np.sqrt(252); dd=(eq/eq.cummax()-1).min()
    tr=r[r.index<"2025-07-01"]; te=r[r.index>="2025-07-01"]; l12=r.iloc[-252:]
    f=lambda x:x.mean()/x.std()*np.sqrt(252)
    print(f"{lab:14s} CAGR {(eq.iloc[-1]**(1/y)-1)*100:5.1f}% Sharpe {sh:4.2f} (train {f(tr):4.2f} / test {f(te):4.2f}) maxDD {dd*100:6.1f}% last12m {((1+l12).prod()-1)*100:+5.1f}%")
for w in [0,0.25,0.33,0.5]: st(df.M+w*df["T"],f"MRD+{w}GLDtom")
st(df["T"],"GLD tom only"); print("corr",round(df.M.corr(df["T"]),3)); print("TOM days/yr", round((df["T"]!=0).mean()*252,1))
