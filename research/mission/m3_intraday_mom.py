import yfinance as yf, pandas as pd, numpy as np
out=[]
for s in ["SPY","QQQ","IWM","TLT","GLD","XLK","SMH","DIA"]:
    h=yf.download(s,period="730d",interval="1h",progress=False,auto_adjust=False,prepost=False)
    if isinstance(h.columns,pd.MultiIndex): h.columns=h.columns.get_level_values(0)
    h.index=h.index.tz_convert("America/New_York")
    d=h.groupby(h.index.date)
    rows=[]
    for day,g in d:
        if len(g)<6: continue
        first=g.iloc[0]; last=g.iloc[-1]
        if last.name.hour!=15: continue
        rows.append(dict(day=day,o=first.Open,c1=first.Close,lo=last.Open,lc=last.Close))
    df=pd.DataFrame(rows).set_index("day")
    dd=yf.download(s,period="5y",progress=False,auto_adjust=False)
    if isinstance(dd.columns,pd.MultiIndex): dd.columns=dd.columns.get_level_values(0)
    dd.index=dd.index.date
    pc=dd.Close.shift(1).reindex(df.index)
    df["sig"]=df.c1/pc-1; df["ret"]=df.lc/df.lo-1
    df=df.dropna()
    n=len(df); half=df.index[n//2]
    for lab,sub in [("H1",df[df.index<half]),("H2",df[df.index>=half])]:
        b=np.polyfit(sub.sig,sub.ret,1)[0]; r=np.corrcoef(sub.sig,sub.ret)[0,1]; t=r*np.sqrt((len(sub)-2)/(1-r*r))
        tr=np.sign(sub.sig)*sub.ret - 0.0006
        big=sub[abs(sub.sig)>sub.sig.abs().quantile(.7)]
        trb=np.sign(big.sig)*big.ret-0.0006
        out.append(f"| {s} | {lab} {sub.index[0]}..{sub.index[-1]} | {len(sub)} | {r:+.3f} | {t:+.2f} | {np.sign(sub.sig).mul(sub.ret).mean()*1e4:+.1f} | {tr.mean()*1e4:+.1f} | {trb.mean()*1e4:+.1f} (n{len(big)}) | {trb.mean()/trb.std()*np.sqrt(252*0.3):+.2f} |")
print("| ETF | half | n | corr | t | gross bp/day | net bp (6bp rt) | top30% |sig| net bp | net Sharpe top30% |")
print("|---|---|---|---|---|---|---|---|---|")
print("\n".join(out))
