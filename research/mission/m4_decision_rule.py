"""12 Dec 2026 (mission M4): how long must the paper forward test run before it tells us anything?
Core = MRD + 0.5 ROT (tools/core_shadow.py rules) on daily data 2005-2026. Block bootstrap (21-day blocks) of the
2005-15 (unseen) daily returns -> distribution of N-month forward results; also a 'broken strategy' null
(same returns minus the mean, i.e. Sharpe 0 with the same vol) -> how often would a dead strategy look good?"""
import sys, os, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import core_shadow as cs
px = yf.download(cs.MRD + cs.ROT + ["SPY"], start="2004-01-01", end="2026-12-12", auto_adjust=True, progress=False)
r, w = cs.run(px["Close"], px["High"], px["Low"], start="2005-07-01")
q = px["Close"]["QQQ"].pct_change().reindex(r.index).fillna(0)
out = []
def sh(x): return x.mean() / x.std() * np.sqrt(252) if x.std() > 0 else 0
for a, b in [("2005-07-01", "2015-12-31"), ("2016-01-01", "2026-12-11")]:
    x = r[a:b]; out.append(f"{a[:4]}-{b[:4]}: CAGR {((1+x).prod()**(252/len(x))-1)*100:.1f}%, Sharpe {sh(x):.2f}, vol {x.std()*np.sqrt(252)*100:.1f}%, "
                           f"maxDD {(((1+x).cumprod()/(1+x).cumprod().cummax())-1).min()*100:.1f}%, QQQ Sharpe {sh(q[a:b]):.2f}")
base = r["2005-07-01":"2015-12-31"].values; qb = q["2005-07-01":"2015-12-31"].values
rng = np.random.default_rng(7); B = 21
def boot(x, y, n_days, sims=4000):
    nb = int(np.ceil(n_days / B)); res = []
    for _ in range(sims):
        st = rng.integers(0, len(x) - B, nb); idx = (st[:, None] + np.arange(B)).ravel()[:n_days]
        a = x[idx]; c = y[idx]
        eq = np.cumprod(1 + a)
        res.append(((eq[-1] - 1), sh(pd.Series(a)), ((eq / np.maximum.accumulate(eq)) - 1).min(), np.prod(1 + c) - 1))
    return np.array(res)
rows = []
null = base - base.mean()
for m in [1, 3, 6, 12, 24]:
    n = 21 * m; R = boot(base, qb, n); N = boot(null, qb, n)
    rows.append(dict(months=m, ret_p10=np.percentile(R[:, 0], 10) * 100,
                     ret_med=np.median(R[:, 0]) * 100, ret_p90=np.percentile(R[:, 0], 90) * 100,
                     p_ret_pos=(R[:, 0] > 0).mean() * 100, p_beat_qqq=(R[:, 0] > R[:, 3]).mean() * 100,
                     dd_p05=np.percentile(R[:, 2], 5) * 100,
                     dead_p_ret_pos=(N[:, 0] > 0).mean() * 100, dead_p_sh_gt_08=(N[:, 1] > 0.8).mean() * 100,
                     live_p_sh_gt_08=(R[:, 1] > 0.8).mean() * 100))
T = pd.DataFrame(rows).round(1)
md = ["# M4 decision rule: how long until the paper test means something (12 Dec 2026, worker)", "",
      "Core = MRD + 0.5 ROT, EOD rules of tools/core_shadow.py, 0.03%/side.", ""] + ["- " + o for o in out] + ["",
      "Block bootstrap (21-day blocks) of unseen 2005-15 days. 'dead' = same returns with the mean removed (Sharpe 0).", "",
      T.to_markdown(index=False), ""]
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "m4_decision_rule.md"), "w").write("\n".join(md))
print("\n".join(md))
