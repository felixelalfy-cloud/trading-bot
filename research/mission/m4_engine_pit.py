"""13 Dec 2026 (run G): whole paper engine with and without PEAD. Reason: point-in-time checks (pead_pit.md,
pead_removed.md) put PEAD at ~0 per trade since 2020 once survivorship is handled, so the honest engine expectation
is closer to the no-PEAD line. Same building blocks as m4_engine_auct.py."""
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
auct = 0.5 * (-(w * tlt) - w.diff().abs().fillna(0) * 0.0003 - w * 0.005 / 252)
full = core + pead + tme + auct; nop = core + tme + auct
rows = []
for per, a, b in [("2005-12", "2005-07", "2012"), ("2013-19", "2013", "2019"), ("2020-26", "2020", "2026")]:
    for nm, r in [("engine (live, biased PEAD)", full), ("engine without PEAD", nop), ("PEAD sleeve alone (biased)", pead), ("QQQ", q)]:
        x = r.loc[a:b]; rows.append(dict(what=nm, period=per, **stats(x), **alpha(x, q.loc[a:b])))
D = pd.DataFrame(rows)
mo = (1 + nop.loc["2005-07":]).resample("ME").prod() - 1
md = ["# Paper engine with vs without PEAD (13 Dec 2026, run G)", "",
      "PEAD here uses the current-member event sample (survivorship up). Point-in-time it is ~0/trade since 2020 (pead_removed.md), so read 'without PEAD' as the honest base and PEAD as a lottery ticket on paper.", "",
      D.to_markdown(index=False), "",
      f"Monthly 2005-26 without PEAD: p10 {mo.quantile(.1)*100:.1f}%, median {mo.median()*100:.1f}%, p90 {mo.quantile(.9)*100:.1f}%, months > 0: {(mo > 0).mean()*100:.0f}%"]
open("m4_engine_pit.md", "w").write("\n".join(md) + "\n"); print("\n".join(md))
