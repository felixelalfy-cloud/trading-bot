"""13 Dec 2026 (worker): whole paper engine now = MRD + 0.5 ROT + PEAD (pead+peadw) + tme (0.5 long Treasury, last 3 days).
tme uses TLT as the stand-in before VGLT exists (corr 0.98). Per period stats + updated monthly yardstick for the scorecard."""
import sys, os, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs
from lib import stats, alpha
ns = {}; exec(open("pead_stop.py").read().split("rows = []")[0], ns); pead = ns["sim"]("L")
px = yf.download(cs.MRD + cs.ROT, start="2004-01-01", end="2026-12-12", auto_adjust=True, progress=False)
core, _ = cs.run(px["Close"], px["High"], px["Low"], start="2005-07-01")
q = px["Close"]["QQQ"].pct_change()
C = px["Close"][["TLT"]].rename(columns={"TLT": "VGLT"})
tme = cs.tme_run(C, start="2005-07-01").reindex(core.index).fillna(0)
pead = pead.reindex(core.index).fillna(0)
old = core + pead; new = old + tme
rows = []
for per, a, b in [("2005-12", "2005-07", "2012"), ("2013-19", "2013", "2019"), ("2020-26", "2020", "2026")]:
    for nm, r in [("core", core), ("core+PEAD (before)", old), ("core+PEAD+tme (now)", new)]:
        x = r.loc[a:b]; rows.append(dict(what=nm, period=per, **stats(x), **alpha(x, q.loc[a:b])))
D = pd.DataFrame(rows)
mo = (1 + new.loc["2005-07":]).resample("ME").prod() - 1
yr = pd.DataFrame({k: (1 + v.loc["2005-07":]).groupby(v.loc["2005-07":].index.year).prod().sub(1).mul(100).round(1) for k, v in [("before", old), ("now", new), ("tme", tme), ("QQQ", q)]})
md = ["# Whole paper engine with tme (13 Dec 2026, worker)", "", D.to_markdown(index=False), "",
      f"Monthly 2005-26 (now): p10 {mo.quantile(.1)*100:.1f}%, median {mo.median()*100:.1f}%, p90 {mo.quantile(.9)*100:.1f}%, months > 0: {(mo > 0).mean()*100:.0f}%",
      "", "## Per year %", "", yr.T.to_markdown()]
open("m4_engine_tme.md", "w").write("\n".join(md)); print("\n".join(md[:5]))
print(yr.tail(6))
