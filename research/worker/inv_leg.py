"""25 Nov 2026 night: does the swing INVERSE LEG (S>1.5, below 20d avg, no boost -> -0.5) help? Recent first, long as check.
QQQ and SPY sleeves, daily closes, cost 2 bp per unit turnover, cash 0. Simplified replica of swing_v3 (no event_risk, no band)."""
import numpy as np, pandas as pd, yfinance as yf
px = {}
for s in ["QQQ", "SPY", "SMH", "^VXN"]:
    d = yf.download(s, start="2003-01-01", progress=False, auto_adjust=True)
    d.columns = d.columns.get_level_values(0); px[s] = d
q = px["QQQ"]; smh = px["SMH"]["Close"]; vxn = px["^VXN"]["Close"]
def zl(x):
    m = x.rolling(252, min_periods=61).mean(); sd = x.rolling(252, min_periods=61).std(); return (x - m) / sd
rq = q["Close"].pct_change()
rel3 = (smh.pct_change().reindex(rq.index) - rq).rolling(3).sum()
S = pd.concat([zl(-rel3), zl(rq.abs()), zl(vxn.reindex(rq.index).ffill())], axis=1).mean(axis=1)
def run(sym, inv_thr=1.5, inv_size=-0.5, gate=2.0, hyst=None):
    d = px[sym]; c, h, l = d["Close"], d["High"], d["Low"]
    r = c.pct_change(); vol = r.rolling(20).std() * np.sqrt(252)
    core = np.minimum(1, 0.20 / vol).where(c >= c.rolling(200).mean(), 0.0)
    below20 = c < c.rolling(20).mean()
    ibs = (c - l) / (h - l)
    on = False; pos = []; prev_inv = False
    for i in range(len(c)):
        if on and i and c.iloc[i] > h.iloc[i-1]: on = False
        elif not on and ibs.iloc[i] < 0.10: on = True
        t = min(2.0, (core.iloc[i] if not np.isnan(core.iloc[i]) else 0) + (1 if on else 0))
        s = S.reindex(c.index).iloc[i]
        if not np.isnan(s):
            t *= 0.5 if s > gate else 1.0
            thr = inv_thr if (hyst is None or not prev_inv) else inv_thr - hyst
            inv = inv_thr is not None and s > thr and below20.iloc[i] and t < 1 and not on
            prev_inv = bool(inv)
            if inv: t += inv_size
        pos.append(max(-1, t))
    p = pd.Series(pos, c.index)
    ret = p.shift(1) * r - p.diff().abs() * 0.0002
    return ret.fillna(0)
def stats(x):
    a = x.mean() * 252; v = x.std() * np.sqrt(252); eq = (1 + x).cumprod(); dd = (eq / eq.cummax() - 1).min()
    return f"ret {a*100:5.1f}%/yr Sharpe {a/v if v else 0:5.2f} maxDD {dd*100:5.1f}%"
variants = {"base inv 1.5": dict(), "no inverse": dict(inv_thr=None), "inv 2.0": dict(inv_thr=2.0),
            "inv 1.5 hyst 0.3": dict(hyst=0.3), "inv 1.0": dict(inv_thr=1.0), "inv -0.25": dict(inv_size=-0.25)}
windows = {"last 60d": 60, "last 6m": 126, "last 12m": 252, "2003-13": ("2003", "2013"), "2014-24": ("2014", "2024"), "all": None}
res = {}
for k, kw in variants.items():
    res[k] = 0.5 * run("QQQ", **kw) + 0.5 * run("SPY", **kw)
for wn, w in windows.items():
    print("==", wn)
    for k, x in res.items():
        y = x.iloc[-w:] if isinstance(w, int) else (x.loc[w[0]:w[1]] if w else x)
        extra = f" | total {y.sum()*100:+.2f}%" if isinstance(w, int) else ""
        print(f"  {k:18s} {stats(y)}{extra}")
last = pd.DataFrame({k: v.tail(25) for k, v in res.items()})
print((last[["base inv 1.5", "no inverse"]] * 100).round(2).tail(25).to_string())
print("days with inverse on (base), last 60d:", int(((S.tail(60) > 1.5)).sum()))
