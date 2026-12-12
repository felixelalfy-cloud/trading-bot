"""12 Dec 2026 pm (worker): PEAD sleeve hedged with a short SPY of the same size (beta ~1 per stock) next to the core.
Rule fixed in advance: hedge only if engine Sharpe improves in all 3 periods."""
import sys, os, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs
from lib import stats, alpha
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "pead_stop.py")).read().split("rows = []")[0]
src = src.replace("out = np.zeros(len(idx)); open_ = []", "out = np.zeros(len(idx)); gx = np.zeros(len(idx)); open_ = []")
src = src.replace("        out[i] = r\n", "        out[i] = r; gx[i] = sum(p[2] for p in open_)\n")
src = src.replace("    return pd.Series(out, index=idx)", "    return pd.Series(out, index=idx), pd.Series(gx, index=idx)")
ns = {}; exec(src, ns)
pead, gx = ns["sim"]("L"); spy = ns["R"]["SPY"].fillna(0)
hedge = -(gx.shift(1).fillna(0) * spy) - gx.diff().abs().fillna(0) * 0.0003
px = yf.download(cs.MRD + cs.ROT, start="2004-01-01", end="2026-12-12", auto_adjust=True, progress=False)
core, _ = cs.run(px["Close"], px["High"], px["Low"], start="2005-07-01"); q = px["Close"]["QQQ"].pct_change()
P = pead.reindex(core.index).fillna(0); Hh = hedge.reindex(core.index).fillna(0)
rows = []
for per, a, b in [("2005-12", "2005-07", "2012"), ("2013-19", "2013", "2019"), ("2020-26", "2020", "2026")]:
    for nm, r in [("core", core), ("core + PEAD", core + P), ("core + PEAD hedged", core + P + Hh), ("PEAD hedged alone", P + Hh)]:
        x = r.loc[a:b]; rows.append(dict(what=nm, period=per, **stats(x), **alpha(x, q.loc[a:b])))
D = pd.DataFrame(rows); md = ["# PEAD sleeve SPY-hedged next to the core (12 Dec 2026 pm, worker)", "", D.to_markdown(index=False),
      "", f"Average PEAD gross exposure: {gx.loc['2005':].mean()*100:.0f}% of the account"]
open(os.path.join(here, "m4_engine_hedge.md"), "w").write("\n".join(md)); print("\n".join(md))
