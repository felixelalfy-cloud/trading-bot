"""12 Dec 2026 pm (worker): PEAD slots now that peadw adds 239 names: max_open 5 (live) vs 7 vs 10, next to the core.
Change only if ENGINE Sharpe and CAGR both improve in all 3 periods (2005-12 / 13-19 / 20-26)."""
import sys, os, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "../../tools"))
import core_shadow as cs
from lib import stats
ns = {}; exec(open(os.path.join(here, "pead_stop.py")).read().split("rows = []")[0], ns)
px = yf.download(cs.MRD + cs.ROT, start="2004-01-01", end="2026-12-12", auto_adjust=True, progress=False)
core, _ = cs.run(px["Close"], px["High"], px["Low"], start="2005-07-01")
rows = []
for K in (5, 7, 10):
    p = ns["sim"]("L", K=K).reindex(core.index).fillna(0); e = core + p
    for per, a, b in [("2005-12", "2005-07", "2012"), ("2013-19", "2013", "2019"), ("2020-26", "2020", "2026")]:
        s = stats(e.loc[a:b]); rows.append(dict(slots=K, period=per, eng_cagr=s["cagr"], eng_sharpe=s["sharpe"], eng_dd=s["maxdd"],
                                                pead_sharpe=stats(p.loc[a:b])["sharpe"]))
D = pd.DataFrame(rows); md = ["# PEAD slots 5 / 7 / 10 next to the core (12 Dec 2026 pm, worker)", "", D.to_markdown(index=False)]
open(os.path.join(here, "pead_slots.md"), "w").write("\n".join(md)); print("\n".join(md))
