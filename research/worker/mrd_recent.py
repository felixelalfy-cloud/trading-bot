"""8 Dec 2026 night worker: the new paper system (bf_live 'mrd': QQQ/SMH/XLK, buy close if IBS<0.3 or RSI2<20 & >SMA200,
exit next close unless the signal repeats) judged on RECENT windows, plus loss-cutting variants (trend filter, VIX-free).
Data: yfinance daily adjusted (2015-). Costs 0.03%/side. Same engine as research/brute/bf.py port()."""
import numpy as np, pandas as pd, yfinance as yf, itertools
SLIP = 0.0003
E = ["QQQ", "SMH", "XLK"]
raw = yf.download(E + ["SPY"], start="2014-01-01", auto_adjust=True, progress=False)

def sim(etfs, ibs_thr=0.3, rsi_thr=20, exit_ibs=0.7, max_hold=1, trend=None, below_mult=1.0):
    rets = {}
    for s in etfs:
        c, h, l = raw["Close"][s].dropna(), raw["High"][s].dropna(), raw["Low"][s].dropna()
        ibs = ((c - l) / (h - l).replace(0, np.nan)).fillna(0.5)
        d = c.diff(); up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean()
        rsi = 100 - 100 / (1 + up / dn.replace(0, np.nan)); sma = c.rolling(200).mean(); sma50 = c.rolling(50).mean()
        pos = np.zeros(len(c)); held = 0; w = 1.0
        for i in range(len(c)):
            if held:
                held += 1
                if ibs.iloc[i] > exit_ibs or rsi.iloc[i] > 70 or held > max_hold: held = 0
            if not held:
                sig = ibs.iloc[i] < ibs_thr or (rsi.iloc[i] < rsi_thr and c.iloc[i] > sma.iloc[i])
                if sig:
                    held = 1
                    up_tr = c.iloc[i] > (sma.iloc[i] if trend == "200" else sma50.iloc[i] if trend == "50" else -1)
                    w = 1.0 if up_tr else below_mult
            pos[i] = w if held else 0.0
        p = pd.Series(pos, index=c.index)
        rets[s] = c.pct_change().fillna(0) * p.shift(1).fillna(0) - p.diff().abs().fillna(0) * SLIP
    return pd.DataFrame(rets).mean(axis=1)

def bh(etfs):
    return raw["Close"][etfs].pct_change().mean(axis=1).fillna(0)

def stats(r, n):
    x = r.iloc[-n:]; eq = (1 + x).cumprod()
    return f"{(eq.iloc[-1]-1)*100:+6.2f}% maxDD {((eq/eq.cummax())-1).min()*100:6.2f}% worst {x.min()*100:+5.2f}% best {x.max()*100:+5.2f}%"

base = sim(E); B = bh(E)
r = base[base.index >= "2016-01-01"]
print("== base mrd (live config) vs buy&hold basket, recent windows (trading days)")
for n in (20, 40, 60, 120, 250):
    print(f"last {n:3d}: mrd {stats(base, n)} | B&H {stats(B, n)}")
yrs = ((1 + r).groupby(r.index.year).prod() - 1) * 100
print("yearly %:", yrs.round(1).to_dict())
# rolling 60-day returns: how often is mrd negative over 60 days, and was -5.8% unusual?
roll = (1 + r).rolling(60).apply(np.prod, raw=True) - 1
print(f"rolling 60d: share negative {(roll < 0).mean()*100:.0f}%, 10th pct {roll.quantile(.1)*100:.1f}%, now {roll.iloc[-1]*100:.1f}%")
# what happened AFTER a negative 60-day window (next 60 days)? (regime persistence check)
fwd = roll.shift(-60)
for lab, m in (("after 60d<-4%", roll < -0.04), ("after 60d>=0", roll >= 0)):
    f = fwd[m].dropna(); print(f"{lab}: next-60d mean {f.mean()*100:+.1f}% (n days {len(f)}), share negative {(f<0).mean()*100:.0f}%")

print("\n== loss-cutting variants: trades taken BELOW the trend line get size x m (2016-now / train<2025-07 / test / last 60 / last 120)")
def sh(x): return x.mean() / x.std() * np.sqrt(252) if x.std() > 0 else 0
for trend, m in itertools.product(["200", "50"], [1.0, 0.5, 0.0]):
    v = sim(E, trend=trend, below_mult=m); v = v[v.index >= "2016-01-01"]
    tr, te = v[v.index < "2025-07-01"], v[v.index >= "2025-07-01"]
    eq = (1 + v).cumprod(); dd = ((eq / eq.cummax()) - 1).min()
    cagr = eq.iloc[-1] ** (252 / len(v)) - 1
    print(f"SMA{trend} below x{m}: CAGR {cagr*100:5.1f}% Sharpe {sh(v):.2f} (train {sh(tr):.2f} test {sh(te):.2f}) maxDD {dd*100:5.1f}% "
          f"last60 {((1+v.iloc[-60:]).prod()-1)*100:+5.1f}% last120 {((1+v.iloc[-120:]).prod()-1)*100:+5.1f}% worst day {v.min()*100:+.1f}%")
# where did the last 60 days lose? by signal type and trend state
print("\n== last 60 days by ETF (base):")
for s in E:
    v = sim([s]); print(s, f"{((1+v.iloc[-60:]).prod()-1)*100:+.2f}%  B&H {((1+raw['Close'][s].pct_change().iloc[-60:]).prod()-1)*100:+.2f}%")
c = raw["Close"][E].iloc[-1]; s200 = raw["Close"][E].rolling(200).mean().iloc[-1]; s50 = raw["Close"][E].rolling(50).mean().iloc[-1]
print("\nnow close vs SMA200 / SMA50:"); print(pd.DataFrame({"close": c, "sma200": s200, "sma50": s50}).round(2))

print("\n== vol-scaled slots: weight = min(1, target / 20d stdev of daily returns) set at entry")
def sim_vs(etfs, tgt, lb=20):
    rets = {}
    for s in etfs:
        c, h, l = raw["Close"][s].dropna(), raw["High"][s].dropna(), raw["Low"][s].dropna()
        ibs = ((c - l) / (h - l).replace(0, np.nan)).fillna(0.5)
        d = c.diff(); up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean()
        rsi = 100 - 100 / (1 + up / dn.replace(0, np.nan)); sma = c.rolling(200).mean(); vol = c.pct_change().rolling(lb).std()
        pos = np.zeros(len(c)); held = 0; w = 1.0
        for i in range(len(c)):
            if held:
                held += 1
                if ibs.iloc[i] > 0.7 or rsi.iloc[i] > 70 or held > 1: held = 0
            if not held:
                if ibs.iloc[i] < 0.3 or (rsi.iloc[i] < 20 and c.iloc[i] > sma.iloc[i]):
                    held = 1; v = vol.iloc[i]; w = min(1.0, tgt / v) if v > 0 else 1.0
            pos[i] = w if held else 0.0
        p = pd.Series(pos, index=c.index)
        rets[s] = c.pct_change().fillna(0) * p.shift(1).fillna(0) - p.diff().abs().fillna(0) * SLIP
    return pd.DataFrame(rets).mean(axis=1)
for tgt in (0.010, 0.0125, 0.015, 0.02, 0.025):
    v = sim_vs(E, tgt); v = v[v.index >= "2016-01-01"]
    tr, te = v[v.index < "2025-07-01"], v[v.index >= "2025-07-01"]
    eq = (1 + v).cumprod(); dd = ((eq / eq.cummax()) - 1).min(); cagr = eq.iloc[-1] ** (252 / len(v)) - 1
    h1, h2 = v[v.index < "2021-01-01"], v[(v.index >= "2021-01-01")]
    print(f"tgt {tgt*100:.2f}%: CAGR {cagr*100:5.1f}% Sharpe {sh(v):.2f} (16-20 {sh(h1):.2f} 21-now {sh(h2):.2f} test {sh(te):.2f}) maxDD {dd*100:5.1f}% "
          f"last20 {((1+v.iloc[-20:]).prod()-1)*100:+5.1f}% last60 {((1+v.iloc[-60:]).prod()-1)*100:+5.1f}% last120 {((1+v.iloc[-120:]).prod()-1)*100:+5.1f}% "
          f"worst {v.min()*100:+.1f}% best {v.max()*100:+.1f}% | top-10 days sum {v.nlargest(10).sum()*100:.1f}% bottom-10 {v.nsmallest(10).sum()*100:.1f}%")
v = base[base.index >= "2016-01-01"]
print(f"BASE           : top-10 days sum {v.nlargest(10).sum()*100:.1f}% bottom-10 {v.nsmallest(10).sum()*100:.1f}%  Sharpe 16-20 {sh(v[v.index<'2021-01-01']):.2f} 21-now {sh(v[v.index>='2021-01-01']):.2f}")
vol_now = raw["Close"][E].pct_change().rolling(20).std().iloc[-1]; print("20d daily stdev now %:", (vol_now*100).round(2).to_dict())
