"""12 Dec 2026 (worker): whole paper engine = MRD + 0.5 ROT + PEAD (pead+peadw) + tme + auct (0.5 SHORT long Treasuries on
return days -4..0 of each 30y auction; TLT stand-in, cost 0.03%/side, no borrow fee on Alpaca paper but 0.5%/yr charged here).
Per period stats, per year, monthly yardstick, and how often auct overlaps ROT holding TLT (net bond exposure)."""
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
tlt = px["Close"]["TLT"].pct_change().reindex(core.index).fillna(0)
A = pd.to_datetime(pd.read_csv("auction_dates_30y.csv").date)
idx = core.index; w = pd.Series(0.0, index=idx)
for a in A:
    i = idx.searchsorted(a)
    if i < len(idx) and idx[i] == a: w.iloc[max(0, i - 4):i + 1] = 1.0
COST = 0.0003
auct = 0.5 * (-(w * tlt) - w.diff().abs().fillna(0) * COST - w * 0.005 / 252)
old = core + pead + tme; new = old + auct
rows = []
for per, a, b in [("2005-12", "2005-07", "2012"), ("2013-19", "2013", "2019"), ("2020-26", "2020", "2026")]:
    for nm, r in [("engine before (core+PEAD+tme)", old), ("engine now (+auct)", new), ("auct alone", auct)]:
        x = r.loc[a:b]; rows.append(dict(what=nm, period=per, **stats(x), **alpha(x, q.loc[a:b])))
D = pd.DataFrame(rows)
mo = (1 + new.loc["2005-07":]).resample("ME").prod() - 1
yr = pd.DataFrame({k: (1 + v.loc["2005-07":]).groupby(v.loc["2005-07":].index.year).prod().sub(1).mul(100).round(1) for k, v in [("before", old), ("now", new), ("auct", auct), ("QQQ", q)]})
md = ["# Whole paper engine with auct (12 Dec 2026, worker)", "", D.to_markdown(index=False), "",
      f"Monthly 2005-26 (now): p10 {mo.quantile(.1)*100:.1f}%, median {mo.median()*100:.1f}%, p90 {mo.quantile(.9)*100:.1f}%, months > 0: {(mo > 0).mean()*100:.0f}%",
      f"auct: days in window per year {w.loc['2006':].groupby(w.loc['2006':].index.year).sum().mean():.0f}; auct years positive {(yr.auct.loc[2006:] > 0).sum()} of {len(yr.loc[2006:])}; corr auct vs before {np.corrcoef(auct.loc['2006':], old.loc['2006':])[0,1]:.2f}",
      "", "## Per year %", "", yr.T.to_markdown()]
open("m4_engine_auct.md", "w").write("\n".join(md)); print("\n".join(md[:8]))
print(yr.tail(8))
