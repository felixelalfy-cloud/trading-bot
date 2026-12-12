"""12 Dec 2026 pm (worker, M7): MRD with real money WITHOUT ETFs (EU retail cannot buy US ETFs like QQQ, but CAN buy US stocks):
signal from QQQ (live MRD rule: IBS < 0.3 or RSI2 < 20 above SMA200), executed in a basket of big Nasdaq stocks (equal weight),
bought at the close, sold at the next close unless the signal repeats. Costs per side: IBKR fixed USD 1 min per order ->
0.05% (10k account), 0.10% (5k), 0.25% (2k) for a 7-stock basket... Survivorship warning: today's mega caps.
Compare with MRD on QQQ itself. Baskets: B7 = AAPL MSFT AMZN GOOGL META NVDA AVGO (from listing), B4 = AAPL MSFT AMZN GOOGL."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats, alpha
B7 = ["AAPL", "MSFT", "AMZN", "GOOGL", "META", "NVDA", "AVGO"]; B4 = ["AAPL", "MSFT", "AMZN", "GOOGL"]
px = yf.download(B7 + ["QQQ"], start="2004-01-01", end="2026-12-12", auto_adjust=True, progress=False)
C, H, L = px["Close"], px["High"], px["Low"]; R = C.pct_change()
q = C["QQQ"]; ibs = (q - L["QQQ"]) / (H["QQQ"] - L["QQQ"]).replace(0, np.nan)
sig = ((ibs < 0.3) | ((rsi2(q) < 20) & (q > q.rolling(200).mean()))).astype(float)
pos = sig.shift(1).fillna(0); trn = pos.diff().abs().fillna(0)
rows = []
for nm, basket in [("QQQ itself", ["QQQ"]), ("B4 basket", B4), ("B7 basket", B7)]:
    br = R[basket].mean(axis=1, skipna=True)
    for cost in ([0.0003] if nm == "QQQ itself" else [0.0005, 0.001, 0.0025]):
        r = pos * br - trn * cost
        for per, a, b in [("2005-15", "2005", "2015"), ("2016-26", "2016", "2026")]:
            x = r.loc[a:b]; rows.append(dict(what=nm, cost_side=cost, period=per, **stats(x), **alpha(x, R["QQQ"].loc[a:b])))
for per, a, b in [("2005-15", "2005", "2015"), ("2016-26", "2016", "2026")]:
    rows.append(dict(what="QQQ hold", period=per, **stats(R["QQQ"].loc[a:b])))
D = pd.DataFrame(rows)
md = ["# MRD executed in a mega-cap STOCK basket (no ETF) (12 Dec 2026 pm, worker)", "", f"Signal days in market: {pos.loc['2005':].mean()*100:.0f}%; round trips/yr ~{trn.loc['2005':].sum()/2/22:.0f}", "", D.to_markdown(index=False)]
open("m7_mrd_basket.md", "w").write("\n".join(md)); print("\n".join(md))
