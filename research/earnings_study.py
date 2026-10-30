# Earnings study: for big US stocks, what happens AFTER an earnings report?
# For each report: surprise %, gap at the next open, day-1 move, and the drift
# over the next 5 and 20 trading days - each compared to SPY (excess return).
import time, json, sys, yfinance as yf, pandas as pd, numpy as np
TICKERS = """AAPL MSFT NVDA AMZN GOOGL META TSLA AVGO AMD NFLX ADBE CRM ORCL INTC QCOM MU
TXN AMAT LRCX KLAC PANW CRWD SNOW SHOP UBER ABNB PYPL SQ COIN PLTR NOW INTU
JPM BAC WFC GS MS C V MA AXP
WMT COST TGT HD LOW NKE SBUX MCD CMG DIS
UNH LLY JNJ PFE MRK ABBV
XOM CVX BA CAT GE DE F GM""".split()
px_all = yf.download(TICKERS + ["SPY"], start="2020-06-01", auto_adjust=True, progress=False, group_by="ticker")
spy = px_all["SPY"]
rows = []
for t in TICKERS:
    for attempt in range(3):
        try:
            ed = yf.Ticker(t).get_earnings_dates(limit=28); break
        except Exception as e:
            time.sleep(3); ed = None
    if ed is None or ed.empty: print("no dates", t, file=sys.stderr); continue
    p = px_all[t].dropna()
    idx = p.index
    for dt, r in ed.iterrows():
        if pd.isna(r.get("Reported EPS")): continue
        d = dt.tz_localize(None) if dt.tzinfo else dt
        # report after ~noon -> market reacts the NEXT trading day; before the open -> same day
        day = pd.Timestamp(d.date())
        pos = idx.searchsorted(day + pd.Timedelta(days=1) if d.hour >= 12 else day)
        if pos < 1 or pos + 21 >= len(idx): continue
        d0 = idx[pos]
        prev_c = p.Close.iloc[pos-1]; o = p.Open.iloc[pos]; c1 = p.Close.iloc[pos]
        c5 = p.Close.iloc[pos+5]; c20 = p.Close.iloc[pos+20]
        s = spy.Close.reindex(idx)
        sp1 = s.iloc[pos]/s.iloc[pos-1]-1; sp5 = s.iloc[pos+5]/s.iloc[pos]-1; sp20 = s.iloc[pos+20]/s.iloc[pos]-1
        rows.append(dict(ticker=t, react_day=str(d0.date()), surprise=r.get("Surprise(%)"),
            gap=round((o/prev_c-1)*100,2), day1=round((c1/prev_c-1)*100,2),
            held=bool(c1 > o),  # closed above its open on reaction day
            ex_day1=round((c1/prev_c-1-sp1)*100,2),
            drift5=round((c5/c1-1-sp5)*100,2), drift20=round((c20/c1-1-sp20)*100,2)))
    time.sleep(0.5)
df = pd.DataFrame(rows).drop_duplicates(["ticker","react_day"])
df.to_csv("research/earnings_dataset.csv", index=False)
print(len(df), "reports,", df.ticker.nunique(), "stocks,", df.react_day.min(), "to", df.react_day.max())
