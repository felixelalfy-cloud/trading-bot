"""12 Dec 2026 pm (worker): tax-loss reversal in large caps (timely: mid-December). Each year buy the 10 worst year-to-date
performers (of the 346 PEAD large caps, data at the close of the ~3rd Friday of December), equal weight, sell at the close
of the last January trading day. Excess vs SPY, after 0.1% round trip. Also the 10 best (control) and all names.
Survivorship warning: today's large caps (losers that later died are missing) -> biased UP for losers."""
import numpy as np, pandas as pd
C = pd.read_pickle('/tmp/claude-0/pead_oc.pkl')['Close']; names = [c for c in C.columns if c != 'SPY']
rows = []
for y in range(2004, 2026):
    d = C.loc[f"{y}-12-15":f"{y}-12-21"].index
    if not len(d): continue
    d0 = d[-1]; ystart = C.loc[:f"{y-1}-12-31"].index[-1]
    jan = C.loc[f"{y+1}-01-01":f"{y+1}-01-31"].index
    if not len(jan): continue
    d1 = jan[-1]
    ytd = (C.loc[d0, names] / C.loc[ystart, names] - 1).dropna()
    fwd = (C.loc[d1, names] / C.loc[d0, names] - 1).dropna()
    spy = C.loc[d1, 'SPY'] / C.loc[d0, 'SPY'] - 1
    lo = ytd.nsmallest(10).index.intersection(fwd.index); hi = ytd.nlargest(10).index.intersection(fwd.index)
    rows.append(dict(year=y, losers=round((fwd[lo].mean() - spy - 0.001) * 100, 2), winners=round((fwd[hi].mean() - spy - 0.001) * 100, 2),
                     all=round((fwd.mean() - spy) * 100, 2), spy=round(spy * 100, 2), loser_names=" ".join(lo[:5])))
T = pd.DataFrame(rows)
def tt(x): return round(x.mean() / x.std() * np.sqrt(len(x)), 2)
summ = []
for per, a, b in [("2004-12", 2004, 2012), ("2013-19", 2013, 2019), ("2020-25", 2020, 2025), ("all", 2004, 2025)]:
    g = T[(T.year >= a) & (T.year <= b)]
    summ.append(dict(period=per, n=len(g), losers_ex=round(g.losers.mean(), 2), t=tt(g.losers), losers_minus_all=round((g.losers - g["all"]).mean(), 2),
                     t_vs_all=tt(g.losers - g["all"]), winners_ex=round(g.winners.mean(), 2)))
md = ["# Tax-loss reversal: YTD losers mid-Dec -> end Jan (12 Dec 2026 pm, worker)", "", pd.DataFrame(summ).to_markdown(index=False), "", T.to_markdown(index=False)]
open("m3_taxloss.md", "w").write("\n".join(md)); print("\n".join(md[:4]))
# this year's list for the record
d0 = C.index[-1]; ytd = (C.loc[d0, names] / C.loc[:"2025-12-31"].iloc[-1][names] - 1).dropna()
print("2026 YTD worst 10 (to", d0.date(), "):", ", ".join(f"{s} {v*100:.0f}%" for s, v in ytd.nsmallest(10).items()))
