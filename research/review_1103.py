import yfinance as yf, pandas as pd
syms="PLTR SHOP COIN TXN AAPL ANET RBLX ORCL AMD NVDA QQQ".split()
d=yf.download(syms,period="5d",interval="5m",prepost=False,progress=False,group_by="ticker")
for s in syms:
    x=d[s].dropna(); x.index=x.index.tz_convert("America/New_York")
    t=x[x.index.date==pd.Timestamp("2026-11-03").date()]
    if t.empty: print(s,"no data"); continue
    def px(hm):
        r=t[t.index.strftime("%H:%M")<=hm]; return r["Close"].iloc[-1]
    tp=(t.High+t.Low+t.Close)/3; vw=(tp*t.Volume).cumsum()/t.Volume.cumsum()
    print(f"{s:5} open {t.Open.iloc[0]:8.2f} lo {t.Low.min():8.2f}@{t.Low.idxmin():%H:%M} hi {t.High.max():8.2f}@{t.High.idxmax():%H:%M} "
          f"9:50 {px('09:50'):8.2f} 11:50 {px('11:50'):8.2f} 14:50 {px('14:50'):8.2f} close {t.Close.iloc[-1]:8.2f} vwap_close {vw.iloc[-1]:8.2f}")
