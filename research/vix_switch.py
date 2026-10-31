# TEST C - VIX term-structure switch: SPY vs cash (BIL) depending on VIX / VIX3M.
# Signal on day t's close -> position from day t+1's open. Returns are open-to-open
# (adjusted), so position p held from open t to open t+1. Cash = BIL (0% before BIL exists).
# Cost 0.05% per switch (each change SPY<->cash).
import yfinance as yf, pandas as pd, numpy as np

COST, OUT = 0.0005, "research/vix_switch_results.txt"
raw = yf.download(["SPY", "BIL", "^VIX", "^VIX3M"], start="2000-01-01", auto_adjust=True,
                  progress=False, group_by="ticker")
vix, vix3m = raw["^VIX"].Close, raw["^VIX3M"].Close
start = vix3m.dropna().index[0]
spy = raw["SPY"][["Open", "Close"]].dropna()
spy = spy[spy.index >= start]
idx = spy.index
vix, vix3m = vix.reindex(idx).ffill(), vix3m.reindex(idx).ffill()
ratio = vix / vix3m
sma200 = raw["SPY"].Close.dropna().rolling(200).mean().reindex(idx)
r_spy = spy.Open.shift(-1) / spy.Open - 1                      # open t -> open t+1
bil = raw["BIL"].Open.reindex(idx)
r_cash = (bil.shift(-1) / bil - 1).fillna(0.0)                 # 0% before BIL exists

def hysteresis(out_cond, back_cond):
    """1 = in SPY, 0 = cash, decided at each close. Go to cash when out_cond, back when back_cond."""
    s, state = [], 1
    for o, b in zip(out_cond, back_cond):
        if state == 1 and o: state = 0
        elif state == 0 and b: state = 1
        s.append(state)
    return pd.Series(s, index=idx)

below200 = spy.Close < sma200
signals = {
    "SPY buy & hold":                 pd.Series(1, index=idx),
    "SPY 200d filter (close>SMA200)": (spy.Close > sma200).astype(int),
    "V1 VIX>VIX3M -> cash":           hysteresis(ratio > 1, ratio < 1),
    "V2 VIX/VIX3M>1.05 -> cash":      hysteresis(ratio > 1.05, ratio < 1),
    "V3 ratio>1.05 & SPY<SMA200":     hysteresis((ratio > 1.05) & below200, ratio < 1),
}

def metrics(r, pos):
    r = r.dropna()
    if len(r) < 20: return dict(CAGR=np.nan, DD=np.nan, Sharpe=np.nan, inv=np.nan)
    eq = (1 + r).cumprod()
    yrs = len(r) / 252
    return dict(CAGR=(eq.iloc[-1] ** (1 / yrs) - 1) * 100, DD=(eq / eq.cummax() - 1).min() * 100,
                Sharpe=r.mean() / r.std() * np.sqrt(252), inv=pos.loc[r.index].mean() * 100)

lines = [f"Data {idx[0].date()} to {idx[-1].date()} (first VIX3M date). Signal at close, trade next open. "
         f"Cost {COST*100:.2f}%/switch. Cash = BIL. Sharpe = daily mean/std*sqrt(252), rf not subtracted.",
         "V1-V3: back to SPY when VIX < VIX3M. V2/V3 go to cash only when ratio > 1.05 (V3 also SPY < SMA200).", "",
         f"{'strategy':32s} {'CAGR':>6s} {'maxDD':>7s} {'Sharpe':>6s} {'inv%':>5s} {'switch':>6s} | "
         f"{'2008-16 CAGR/DD/Sh':>20s} | {'2017-now CAGR/DD/Sh':>20s} | worst year"]
for name, sig in signals.items():
    pos = sig.shift(1).fillna(1).astype(int)        # held from today's open = yesterday's signal
    if name == "SPY buy & hold": pos[:] = 1
    sw = pos.diff().abs().fillna(0)
    r = (pos * r_spy + (1 - pos) * r_cash - sw * COST).iloc[:-1]
    m = metrics(r, pos)
    a = metrics(r[(r.index >= "2008-01-01") & (r.index < "2017-01-01")], pos)
    b = metrics(r[r.index >= "2017-01-01"], pos)
    yr = (1 + r).groupby(r.index.year).prod() - 1
    lines.append(f"{name:32s} {m['CAGR']:+5.1f}% {m['DD']:+6.1f}% {m['Sharpe']:6.2f} {m['inv']:4.0f}% {int(sw.sum()):6d} | "
                 f"{a['CAGR']:+5.1f}% {a['DD']:+6.1f}% {a['Sharpe']:4.2f} | {b['CAGR']:+5.1f}% {b['DD']:+6.1f}% {b['Sharpe']:4.2f} | "
                 f"{yr.idxmin()} {yr.min()*100:+.1f}%")
txt = "\n".join(lines)
print(txt)
open(OUT, "w").write(txt + "\n")
