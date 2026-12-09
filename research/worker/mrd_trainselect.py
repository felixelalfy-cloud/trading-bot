# 9 Dec 2026 night worker: Path F - is the live MRD parameter set (IBS<0.3 or RSI2<20 & >SMA200) an artefact of full-period selection?
# Select params on TRAIN only (2006-2016), report TEST (2017-2026) and the last 60/120 trading days. Daily closes (yfinance), cost 2 bp/side.
import yfinance as yf, pandas as pd, numpy as np, itertools
SYMS = ["QQQ", "SMH", "XLK"]; COST = 0.0002
px = {}
for s in SYMS:
    d = yf.download(s, start="2005-01-01", interval="1d", progress=False, auto_adjust=True); d.columns = [c[0] for c in d.columns]; px[s] = d
def sig(d, ibs_t, rsi_t):
    c = d.Close; ch = c.diff()
    rsi = 100 - 100 / (1 + ch.clip(lower=0).ewm(alpha=.5, adjust=False).mean() / (-ch.clip(upper=0)).ewm(alpha=.5, adjust=False).mean())
    ibs = (c - d.Low) / (d.High - d.Low).replace(0, np.nan)
    return ((ibs < ibs_t) | ((rsi < rsi_t) & (c > c.rolling(200).mean()))).fillna(False)
def daily_ret(ibs_t, rsi_t):
    out = []
    for s in SYMS:
        d = px[s]; on = sig(d, ibs_t, rsi_t).astype(int)      # hold from close t to close t+1 when on[t]
        r = d.Close.pct_change().shift(-1) * on
        trades = on.diff().abs().fillna(on)                    # entries+exits
        out.append((r - trades * COST) / 3)
    return pd.concat(out, axis=1).sum(axis=1).dropna()
def stats(r):
    if len(r) < 5: return np.nan, np.nan
    return r.mean() * 252, (r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else np.nan)
grid = list(itertools.product([0.15, 0.2, 0.25, 0.3, 0.35, 0.4], [5, 10, 15, 20, 25, 30, 0]))
rows = []
for it, rt in grid:
    r = daily_ret(it, rt)
    tr, te = r[:"2016-12-31"], r["2017-01-01":]
    rows.append(dict(ibs=it, rsi=rt, tr_sh=stats(tr)[1], te_sh=stats(te)[1], te_ann=stats(te)[0] * 100,
                     l60=r[-60:].sum() * 100, l120=r[-120:].sum() * 100))
df = pd.DataFrame(rows).round(2)
print(df.sort_values("tr_sh", ascending=False).head(8).to_string(index=False))
best = df.sort_values("tr_sh", ascending=False).iloc[0]
live = df[(df.ibs == 0.3) & (df.rsi == 20)].iloc[0]
print("\nTRAIN-picked:", best.to_dict()); print("LIVE params :", live.to_dict())
print("rank of live params on TRAIN:", int((df.tr_sh > live.tr_sh).sum()) + 1, "of", len(df))
print("TEST Sharpe median of all", len(df), "cells:", df.te_sh.median(), "| share of cells with TEST Sharpe>0.8:", round((df.te_sh > 0.8).mean(), 2))
bh = pd.concat([px[s].Close.pct_change().shift(-1) / 3 for s in SYMS], axis=1).sum(axis=1).dropna()
print("basket B&H TEST Sharpe", round(stats(bh["2017-01-01":])[1], 2), "| last60", round(bh[-60:].sum() * 100, 1), "% last120", round(bh[-120:].sum() * 100, 1), "%")
