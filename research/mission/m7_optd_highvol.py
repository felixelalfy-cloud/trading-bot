"""17 Dec 2026 (run J): option D is ~82% cash now because QQQ 21d vol is very high. What did that cost / save historically?
For every month-end with QQQ 21d vol > 30% (2005-2026), compare the next 3/6/12 months of option D (frozen rule, optd_shadow.run)
with QQQ buy & hold and with a 50/50 QQQ/cash mix. Answers: 'is sitting in cash at high vol a mistake?'"""
import sys, os, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import optd_shadow as o
px = o.download(["QQQ", "TLT", "GLD", "SHY"], start="2004-06-01").dropna()
r, W, q = o.run(px, start="2005-01-01")
vol = px["QQQ"].pct_change().rolling(21).std() * np.sqrt(252)
me = r.resample("ME").last().index
idx = r.index; mes = [idx[idx <= d][-1] for d in me]
eq, qe = (1 + r).cumprod(), (1 + q).cumprod()
rows = []
for d in mes:
    v = vol.loc[d]
    if v <= 0.30: continue
    i = idx.get_loc(d); row = {"date": d, "vol": v, "qqq_w": W.shift(-1).loc[d, "QQQ"] if d in W.index else np.nan}
    for h, n in (("3m", 63), ("6m", 126), ("12m", 252)):
        if i + n >= len(idx): row[f"D_{h}"] = row[f"Q_{h}"] = np.nan; continue
        row[f"D_{h}"] = eq.iloc[i + n] / eq.iloc[i] - 1; row[f"Q_{h}"] = qe.iloc[i + n] / qe.iloc[i] - 1
    rows.append(row)
T = pd.DataFrame(rows).set_index("date")
out = ["# Option D vs QQQ after high-vol month-ends (17 Dec 2026, run J)", "", f"QQQ 21d vol now {vol.iloc[-1]:.0%}. {len(T)} month-ends with vol > 30% "
       "(2005-2026; overlapping episodes).", "", "| month-end | QQQ vol | D 3m | QQQ 3m | D 6m | QQQ 6m | D 12m | QQQ 12m |", "|---|---|---|---|---|---|---|---|"]
for d, x in T.iterrows():
    f = lambda v: "-" if pd.isna(v) else f"{v*100:+.1f}%"
    out.append(f"| {d:%Y-%m} | {x.vol:.0%} | {f(x.D_3m)} | {f(x.Q_3m)} | {f(x.D_6m)} | {f(x.Q_6m)} | {f(x.D_12m)} | {f(x.Q_12m)} |")
out += ["", "| horizon | D mean | QQQ mean | D median | QQQ median | D worst | QQQ worst | D beats QQQ |", "|---|---|---|---|---|---|---|---|"]
for h in ("3m", "6m", "12m"):
    a, b = T[f"D_{h}"].dropna(), T[f"Q_{h}"].dropna()
    out.append(f"| {h} | {a.mean()*100:+.1f}% | {b.mean()*100:+.1f}% | {a.median()*100:+.1f}% | {b.median()*100:+.1f}% | {a.min()*100:+.1f}% | {b.min()*100:+.1f}% | {(a > b.loc[a.index]).mean():.0%} |")
open(__file__.replace(".py", ".md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
