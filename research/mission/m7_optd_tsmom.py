"""17 Dec 2026 (run K): option D with a TREND-FOLLOWING leg instead of the TLT/gold rotation? NEW data: AQR 'Time Series Momentum
Factors, Monthly' (Moskowitz-Ooi-Pedersen, 58 futures, excess returns, 1985-05/2026; aqr.com data sets, fetched 17 Dec 2026).
Monthly test, 2005-15 / 2016-May 2026 (GLD exists from Nov 2004):
  D_live : 0.5 x vol-managed Nasdaq (min(1, 15% / 21d vol of QQQ) at each month-end, rest SHY) + 0.5 x rotation (better of TLT/GLD
           by 126d return if > 0, else SHY) - the frozen live rule (optd_shadow.weights), monthly returns, no band/fees (same for all).
  D_trend: same Nasdaq half + 0.5 x trend fund = SHY + TSMOM scaled to 10%/yr vol (ex-ante 36m sd) - 1.5%/yr fee (UCITS
           managed-futures funds charge ~1-2%).
  D_mix  : Nasdaq half + 0.25 rotation + 0.25 trend.
Pass (to change option D) = D_trend or D_mix Sharpe higher than D_live in BOTH halves by >= 0.10 (frozen rule needs a big reason)."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "..", "tools"))
import numpy as np, pandas as pd, yfdl, optd_shadow as o

x = pd.read_excel("/tmp/claude-0/aqr/tsmom.xlsx", sheet_name=0, header=None)
hdr = x.index[x[1].astype(str).eq("TSMOM")][0]
ts = x.iloc[hdr + 1:, :2].dropna(); ts.columns = ["d", "tsmom"]
ts = ts.set_index(pd.to_datetime(ts.d)).tsmom.astype(float)
ts.index = ts.index.to_period("M")
px = yfdl.close(["QQQ", "TLT", "GLD", "SHY"], start="2002-08-01").dropna()
W = o.weights(px)                                    # month-end target weights (QQQ, TLT, GLD, SHY)
W.index = W.index.to_period("M")
m = px.resample("ME").last(); mr = m.pct_change(); mr.index = mr.index.to_period("M")
rows = []
nas_w = W["QQQ"]; rot = W[["TLT", "GLD"]]
sd = ts.rolling(36).std().shift(1) * np.sqrt(12)
trend = mr["SHY"] + (0.10 / sd) * ts - 0.015 / 12
idx = [p for p in mr.index if (p - 1) in W.index and p in ts.index and not np.isnan(sd.get(p, np.nan))]
for p in idx:
    w = W.loc[p - 1]
    nas = w["QQQ"] * mr.at[p, "QQQ"] + (0.5 - w["QQQ"]) * mr.at[p, "SHY"]
    rotw = w["TLT"] + w["GLD"]
    rotr = w["TLT"] * mr.at[p, "TLT"] + w["GLD"] * mr.at[p, "GLD"] + (0.5 - rotw) * mr.at[p, "SHY"]
    rows.append(dict(p=p, D_live=nas + rotr, D_trend=nas + 0.5 * trend[p], D_mix=nas + 0.5 * rotr + 0.25 * trend[p],
                     trend_alone=trend[p], qqq=mr.at[p, "QQQ"]))
R = pd.DataFrame(rows).set_index("p")
def st(r):
    eq = (1 + r).cumprod()
    return dict(cagr=round((eq.iloc[-1] ** (12 / len(r)) - 1) * 100, 1), sharpe=round(r.mean() / r.std() * np.sqrt(12), 2),
                maxdd=round((eq / eq.cummax() - 1).min() * 100, 1))
out = []
for per, a, b in (("2005-15", "2005-01", "2015-12"), ("2016-26", "2016-01", "2026-12")):
    s = R.loc[pd.Period(a, "M"):pd.Period(b, "M")]
    for c in R.columns: out.append(dict(variant=c, period=per, months=len(s), **st(s[c])))
O = pd.DataFrame(out)
corr = R[["D_live", "trend_alone"]].corr().iloc[0, 1]
yr = R.groupby(R.index.year).apply(lambda g: ((1 + g).prod() - 1) * 100).round(1)
with open(os.path.join(H, "m7_optd_tsmom.md"), "w") as f:
    f.write("# Option D: trend-following leg instead of TLT/gold rotation (17 Dec 2026, run K)\n\n" + __doc__.split("\n", 1)[1] + "\n\n")
    f.write(O.to_markdown(index=False) + f"\n\nCorrelation D_live vs trend leg (monthly): {corr:.2f}. Last month: {R.index[-1]}.\n\nPer year (%):\n\n" + yr.to_markdown() + "\n")
print(O.to_string()); print("corr", round(corr, 2)); print(yr.tail(8).to_string())
