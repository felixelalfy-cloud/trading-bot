"""12 Dec 2026 pm (worker): whole paper engine as now = MRD + 0.5 ROT (core_shadow rules) + PEAD sleeve (pead + peadw, tilt,
shared 5 slots, 40d). Does PEAD add to the core? Per period, Sharpe / CAGR / DD / alpha vs QQQ; correlation core vs PEAD.
Also updates the 1-month yardstick (block bootstrap of 2005-15 + 2016-26 days) for the scorecard."""
import sys, os, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs
from lib import stats, alpha
import importlib.util
spec = importlib.util.spec_from_file_location("ps", os.path.join(os.path.dirname(os.path.abspath(__file__)), "pead_stop.py"))
src = open(spec.origin).read().split("rows = []")[0]; ns = {}; exec(src, ns)
pead = ns["sim"]("L")
px = yf.download(cs.MRD + cs.ROT, start="2004-01-01", end="2026-12-12", auto_adjust=True, progress=False)
core, _ = cs.run(px["Close"], px["High"], px["Low"], start="2005-07-01")
q = px["Close"]["QQQ"].pct_change()
pead = pead.reindex(core.index).fillna(0); eng = core + pead
rows = []
for per, a, b in [("2005-12", "2005-07", "2012"), ("2013-19", "2013", "2019"), ("2020-26", "2020", "2026")]:
    for nm, r in [("core MRD+0.5ROT", core), ("core + PEAD", eng)]:
        x = r.loc[a:b]; rows.append(dict(what=nm, period=per, **stats(x), **alpha(x, q.loc[a:b]), corr=round(core.loc[a:b].corr(pead.loc[a:b]), 2)))
D = pd.DataFrame(rows)
mo = (1 + eng.loc["2005-07":]).resample("ME").prod() - 1
md = ["# Whole paper engine with the new PEAD sleeve (12 Dec 2026 pm, worker)", "", D.to_markdown(index=False), "",
      f"Monthly returns 2005-26 (engine): p10 {mo.quantile(.1)*100:.1f}%, median {mo.median()*100:.1f}%, p90 {mo.quantile(.9)*100:.1f}%, "
      f"months > 0: {(mo > 0).mean()*100:.0f}%"]
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "m4_engine_full.md"), "w").write("\n".join(md)); print("\n".join(md))
