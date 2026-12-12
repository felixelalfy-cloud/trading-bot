"""12 Dec 2026 pm (worker, M7): can the ~1,000 EUR IBKR account run basket MRD? Fewer stocks = bigger orders = lower % cost:
top-1 (1 x ~1,170 USD: 0.35/1170 = 0.03% + spread ~0.01-0.02 -> ~0.05%/side), top-2 (~585 each -> ~0.08%), top-4 (~0.12%).
Point-in-time leaders as in m7_mrd_basket_pit.py. QQQ signal. Pass bar: 2005-26 Sharpe >= 0.8, t >= 2."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats, alpha
BL = {(2005, 2009): ["MSFT", "INTC", "CSCO", "QCOM"], (2010, 2014): ["AAPL", "MSFT", "GOOGL", "ORCL"],
      (2015, 2019): ["AAPL", "GOOGL", "MSFT", "AMZN"], (2020, 2026): ["AAPL", "MSFT", "AMZN", "GOOGL"]}
syms = sorted({s for v in BL.values() for s in v})
px = yf.download(syms + ["QQQ"], start="2004-01-01", end="2026-12-12", auto_adjust=True, progress=False)
C, H, L = px["Close"], px["High"], px["Low"]; R = C.pct_change()
q = C["QQQ"]; ibs = (q - L["QQQ"]) / (H["QQQ"] - L["QQQ"]).replace(0, np.nan)
pos = ((ibs < 0.3) | ((rsi2(q) < 20) & (q > q.rolling(200).mean()))).astype(float).shift(1).fillna(0); trn = pos.diff().abs().fillna(0)
rows = []
for k, cost in [(1, 0.0005), (2, 0.0008), (4, 0.0012)]:
    br = pd.Series(np.nan, index=C.index)
    for (a, b), names in BL.items():
        m = (C.index.year >= a) & (C.index.year <= b); br[m] = R.loc[m, names[:k]].mean(axis=1)
    r = (pos * br - trn * cost).loc["2005":]
    for per, a, b in [("2005-15", "2005", "2015"), ("2016-26", "2016", "2026"), ("2005-26", "2005", "2026")]:
        x = r.loc[a:b]; rows.append(dict(stocks=k, cost_side=cost, period=per, **stats(x), **alpha(x, R["QQQ"].loc[a:b])))
D = pd.DataFrame(rows); md = ["# Basket MRD for a ~1,000 EUR account (12 Dec 2026 pm, worker)", "", D.to_markdown(index=False)]
open("m7_mrd_basket_small.md", "w").write("\n".join(md)); print("\n".join(md))
