"""17 Dec 2026 (run M): is option D's core idea (vol-managed equity: weight = min(1, 15% / 21d realized vol), set at month-end, rest in
T-bills) real outside the data it was picked on? Ken French daily market excess returns (data_kf/): US 1927-1998 (never used: option D
was tested 2005-26), Europe / Japan / Asia-Pacific ex Japan 1990-2026 (never used). Compare with buy & hold excess return, no costs
(monthly, ~0.5 orders). Pass = higher Sharpe than buy & hold in each block, and max DD smaller."""
import os, numpy as np, pandas as pd
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_kf")
def load(f):
    d = pd.read_csv(os.path.join(H, f), skiprows=lambda i: False, header=None, names=["d", "m", "s", "h", "rf"], dtype=str)
    d = d[d.d.str.strip().str.fullmatch(r"\d{8}")]
    x = pd.Series(pd.to_numeric(d.m).values / 100, index=pd.to_datetime(d.d.str.strip()))
    return x[x > -0.99]
S = {"US": load("F-F_Research_Data_Factors_daily.csv"), "Europe": load("Europe_3_Factors_Daily.csv"),
     "Japan": load("Japan_3_Factors_Daily.csv"), "AsiaPac": load("Asia_Pacific_ex_Japan_3_Factors_Daily.csv")}
def st(r):
    eq = (1 + r).cumprod()
    return round(r.mean() / r.std() * np.sqrt(252), 2), round((eq / eq.cummax() - 1).min() * 100, 1), round(r.mean() * 252 * 100, 1)
rows = []
import sys
TGT = float(sys.argv[1]) if len(sys.argv) > 1 else 0.15
for k, r in S.items():
    vol = r.rolling(21).std() * np.sqrt(252)
    me = r.groupby(r.index.to_period("M")).apply(lambda g: g.index[-1])
    w = pd.Series(np.minimum(1, TGT / vol.loc[me.values]).values, index=me.values).reindex(r.index).ffill().shift(1)
    vm = (r * w).dropna()
    blocks = [("1927-62", "1927", "1962"), ("1963-98", "1963", "1998")] if k == "US" else [("1990-2007", "1990", "2007"), ("2008-26", "2008", "2026")]
    for p, a, b in blocks:
        bh, v = st(r[a:b]), st(vm[a:b])
        rows.append(dict(market=k, period=p, bh_sharpe=bh[0], vm_sharpe=v[0], bh_dd=bh[1], vm_dd=v[1], bh_excess_pct=bh[2], vm_excess_pct=v[2],
                         avg_w=round(w[a:b].mean(), 2)))
t = pd.DataFrame(rows)
t["pass"] = (t.vm_sharpe > t.bh_sharpe) & (t.vm_dd > t.bh_dd)
open(__file__.replace(".py", ".md"), "a" if TGT != 0.15 else "w").write((f"\n\n## target {TGT:.0%}\n\n" if TGT != 0.15 else "# Vol-managed equity outside the test data (17 Dec 2026, run M)\n\n" + __doc__.split("\n", 1)[1] + "\n\n") + t.to_markdown(index=False) + "\n")
print(t.to_string())
