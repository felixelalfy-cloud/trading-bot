"""17 Dec 2026 (run M): worst case for option D's EQUITY half in history it never saw: US market 1927-98 (Ken French daily, data_kf/).
Book = 0.5 x min(1, 15% / 21d vol) x market + rest in T-bills (the rotation half is left in T-bills here: no gold/long-bond daily data
before 1975 -> this shows the stock side only). Monthly weights, no costs. Max drawdown and worst 12 months by block, vs 50% stocks static."""
import os, numpy as np, pandas as pd
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_kf")
k = pd.read_csv(os.path.join(H, "F-F_Research_Data_Factors_daily.csv"), header=None, names=["d", "m", "s", "h", "rf"], dtype=str)
k = k[k.d.str.strip().str.fullmatch(r"\d{8}")]; ix = pd.to_datetime(k.d.str.strip())
ex = pd.Series(pd.to_numeric(k.m).values / 100, index=ix); rf = pd.Series(pd.to_numeric(k.rf).values / 100, index=ix); mk = ex + rf
vol = mk.rolling(21).std() * np.sqrt(252)
me = mk.groupby(mk.index.to_period("M")).apply(lambda g: g.index[-1])
w = pd.Series(0.5 * np.minimum(1, 0.15 / vol.loc[me.values]).values, index=me.values).reindex(mk.index).ffill().shift(1)
book = (w * mk + (1 - w) * rf).dropna(); stat = (0.5 * mk + 0.5 * rf).loc[book.index]
def dd(x): eq = (1 + x).cumprod(); return round((eq / eq.cummax() - 1).min() * 100, 1)
def w12(x): return round(((1 + x).rolling(252).apply(np.prod, raw=True) - 1).min() * 100, 1)
rows = []
for p, a, b in (("1927-45", "1927", "1945"), ("1946-72", "1946", "1972"), ("1973-98", "1973", "1998"), ("1927-98", "1927", "1998")):
    rows.append(dict(period=p, optD_stock_half_dd=dd(book[a:b]), static50_dd=dd(stat[a:b]), optD_worst12m=w12(book[a:b]), static50_worst12m=w12(stat[a:b]),
                     optD_cagr=round(((1 + book[a:b]).prod() ** (252 / len(book[a:b])) - 1) * 100, 1), static_cagr=round(((1 + stat[a:b]).prod() ** (252 / len(stat[a:b])) - 1) * 100, 1)))
t = pd.DataFrame(rows)
open(__file__.replace(".py", ".md"), "w").write("# Option D stock half in 1927-98 (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n" + t.to_markdown(index=False) + "\n")
print(t.to_string())
