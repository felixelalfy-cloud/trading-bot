"""12 Dec 2026 pm (worker, M7): basket MRD with a point-in-time basket (approx. the 4 largest Nasdaq-100 stocks at the start of each
5-year block, from memory of market caps), to reduce the survivorship of 'today's winners':
2005-09 MSFT INTC CSCO QCOM | 2010-14 AAPL MSFT GOOGL ORCL | 2015-19 AAPL GOOGL MSFT AMZN | 2020-26 AAPL MSFT AMZN GOOGL."""
import numpy as np, pandas as pd, yfinance as yf
from lib import rsi2, stats, alpha
BL = {(2005, 2009): ["MSFT", "INTC", "CSCO", "QCOM"], (2010, 2014): ["AAPL", "MSFT", "GOOGL", "ORCL"],
      (2015, 2019): ["AAPL", "GOOGL", "MSFT", "AMZN"], (2020, 2026): ["AAPL", "MSFT", "AMZN", "GOOGL"]}
syms = sorted({s for v in BL.values() for s in v})
px = yf.download(syms + ["QQQ"], start="2004-01-01", end="2026-12-12", auto_adjust=True, progress=False)
C, H, L = px["Close"], px["High"], px["Low"]; R = C.pct_change()
q = C["QQQ"]; ibs = (q - L["QQQ"]) / (H["QQQ"] - L["QQQ"]).replace(0, np.nan)
pos = ((ibs < 0.3) | ((rsi2(q) < 20) & (q > q.rolling(200).mean()))).astype(float).shift(1).fillna(0); trn = pos.diff().abs().fillna(0)
br = pd.Series(np.nan, index=C.index)
for (a, b), names in BL.items():
    m = (C.index.year >= a) & (C.index.year <= b); br[m] = R.loc[m, names].mean(axis=1)
rows = []
for cost in (0.0003, 0.0005, 0.001):
    r = (pos * br - trn * cost).loc["2005":]
    for per, a, b in [("2005-09", "2005", "2009"), ("2010-14", "2010", "2014"), ("2015-19", "2015", "2019"), ("2020-26", "2020", "2026"), ("2005-26", "2005", "2026")]:
        x = r.loc[a:b]; rows.append(dict(cost_side=cost, period=per, **stats(x), **alpha(x, R["QQQ"].loc[a:b])))
qm = (pos * R["QQQ"] - trn * 0.0003).loc["2005":]
for per, a, b in [("2005-09", "2005", "2009"), ("2010-14", "2010", "2014"), ("2015-19", "2015", "2019"), ("2020-26", "2020", "2026"), ("2005-26", "2005", "2026")]:
    rows.append(dict(cost_side="QQQ-MRD 0.03%", period=per, **stats(qm.loc[a:b])))
D = pd.DataFrame(rows); md = ["# Basket MRD, point-in-time top-4 (12 Dec 2026 pm, worker)", "", D.to_markdown(index=False)]
open("m7_mrd_basket_pit.md", "w").write("\n".join(md)); print("\n".join(md))
