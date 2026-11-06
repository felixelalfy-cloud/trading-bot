import yfinance as yf, pandas as pd
for iv,per in [("5m","60d"),("1h","730d")]:
    x=yf.download("NQ=F",period=per,interval=iv,progress=False,auto_adjust=False); x.columns=[c[0] for c in x.columns]
    x.to_csv(f"nq_{iv}.csv"); print(iv,len(x),x.index[0],x.index[-1])
