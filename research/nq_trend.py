# TEST D - NQ market-structure trend rules (5-bar fractal swings) vs 50/200 SMA baseline.
# Swing high at bar i = High[i] > High of the 2 bars before AND after. It is only KNOWN at the
# close of bar i+2 (no lookahead). Signal at close t -> trade at open t+1. P&L open-to-open.
# NQ=F is Yahoo's continuous front month, NOT roll-adjusted: roll gaps are in the P&L.
# QQQ cross-check: same rules, results in % of price (cost 0.02%/round trip, assumption).
import yfinance as yf, pandas as pd, numpy as np

NQ_MULT, MNQ_MULT, NQ_COST, MNQ_COST = 20, 2, 25.0, 3.0   # MNQ cost per round trip = assumption
QQQ_COST_PCT, SPLIT, OUT = 0.02, "2013-01-01", "research/nq_trend_results.txt"

def load(t):
    d = yf.download(t, start="1999-01-01", auto_adjust=True, progress=False)
    if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
    d = d[["Open", "High", "Low", "Close"]].dropna()
    return d[(d > 0).all(axis=1) & (d.High >= d.Low)]

def positions(d, rule):
    """Target position (+1/0/-1) decided at each close."""
    h, l, c = d.High.values, d.Low.values, d.Close.values
    n = len(d)
    if rule == 3:
        s50, s200 = d.Close.rolling(50).mean(), d.Close.rolling(200).mean()
        return (s50 > s200).astype(int).values
    sh = [i for i in range(2, n - 2) if h[i] > max(h[i-2], h[i-1], h[i+1], h[i+2])]
    sl = [i for i in range(2, n - 2) if l[i] < min(l[i-2], l[i-1], l[i+1], l[i+2])]
    pos, state, ih, il = np.zeros(n, int), 0, 0, 0
    H, L = [], []                                  # confirmed swing values so far
    for t in range(n):
        while ih < len(sh) and sh[ih] + 2 <= t: H.append(h[sh[ih]]); ih += 1
        while il < len(sl) and sl[il] + 2 <= t: L.append(l[sl[il]]); il += 1
        if len(H) >= 2 and len(L) >= 2:
            up = H[-1] > H[-2] and L[-1] > L[-2]
            dn = H[-1] < H[-2] and L[-1] < L[-2]
            if state == 1 and c[t] < L[-1]: state = 0
            if state == -1 and c[t] > H[-1]: state = 0
            if state == 0 and up and c[t] > L[-1]: state = 1
            if state == 0 and rule == 2 and dn and c[t] < H[-1]: state = -1
        pos[t] = state
    return pos

def backtest(d, target):
    """pos[t] held open t -> open t+1 = target from close t-1. Returns daily pts and trade list."""
    o = d.Open.values
    pos = np.r_[0, target[:-1]]
    pts = pos[:-1] * np.diff(o)                       # day t pnl in points
    trades, cur = [], None
    for t in range(len(pos) - 1):
        if pos[t] != (pos[t-1] if t else 0):
            if cur: trades.append(cur); cur = None
            if pos[t] != 0: cur = dict(entry=d.index[t], side=pos[t], px=o[t], pts=0.0)
        if cur: cur["pts"] += pts[t]
    if cur: trades.append(cur)                        # still open: marked at last open
    tr = pd.DataFrame(trades)
    return pd.Series(pts, index=d.index[:-1]), np.abs(np.diff(np.r_[0, pos])), tr

def streak(x):
    best = cur = 0
    for v in x: cur = cur + 1 if v < 0 else 0; best = max(best, cur)
    return best

def pf(x): return x[x > 0].sum() / -x[x < 0].sum() if (x < 0).any() else np.inf

def report_nq(name, d, target):
    daily, chg, tr = backtest(d, target)
    if tr.empty: return [f"{name}: no trades"], False
    tr["nq"] = tr.pts * NQ_MULT - NQ_COST
    tr["mnq"] = tr.pts * MNQ_MULT - MNQ_COST
    eq_nq = (daily * NQ_MULT - pd.Series(chg[:-1] * NQ_COST / 2, index=daily.index)).cumsum()
    eq_mnq = (daily * MNQ_MULT - pd.Series(chg[:-1] * MNQ_COST / 2, index=daily.index)).cumsum()
    dd = lambda e: (e - e.cummax()).min()
    a, b = tr[tr.entry < SPLIT], tr[tr.entry >= SPLIT]
    ok = a.nq.sum() > 0 and b.nq.sum() > 0 and pf(tr.nq) > 1.2
    return [f"## {name}",
            f"  trades {len(tr)}  win {np.mean(tr.nq > 0)*100:.0f}%  avg/trade NQ ${tr.nq.mean():+,.0f} MNQ ${tr.mnq.mean():+,.0f}  "
            f"PF {pf(tr.nq):.2f}  total NQ ${tr.nq.sum():+,.0f} (MNQ ${tr.mnq.sum():+,.0f})",
            f"  max DD NQ ${dd(eq_nq):,.0f}  MNQ ${dd(eq_mnq):,.0f}  longest losing streak {streak(tr.nq)}  "
            f"time in market {np.mean(target != 0)*100:.0f}%",
            f"  2000-12: n={len(a)} total ${a.nq.sum():+,.0f} avg ${a.nq.mean() if len(a) else 0:+,.0f} PF {pf(a.nq):.2f} | "
            f"2013-now: n={len(b)} total ${b.nq.sum():+,.0f} avg ${b.nq.mean() if len(b) else 0:+,.0f} PF {pf(b.nq):.2f}",
            f"  VERDICT positive in BOTH periods AND PF>1.2: {'YES' if ok else 'NO'}", ""], ok

def report_qqq(name, d, target):
    daily, chg, tr = backtest(d, target)
    if tr.empty: return [f"  {name}: no trades"]
    tr["pct"] = tr.pts / tr.px * 100 - QQQ_COST_PCT
    r = daily / d.Open.iloc[:-1].values - pd.Series(chg[:-1] * QQQ_COST_PCT / 200, index=daily.index)
    eq = (1 + r).cumprod()
    a, b = tr[tr.entry < SPLIT], tr[tr.entry >= SPLIT]
    return [f"  {name:28s} trades {len(tr):4d} win {np.mean(tr.pct > 0)*100:3.0f}% avg {tr.pct.mean():+.2f}% PF {pf(tr.pct):.2f} "
            f"CAGR {(eq.iloc[-1]**(252/len(eq))-1)*100:+.1f}% maxDD {(eq/eq.cummax()-1).min()*100:.0f}% streak {streak(tr.pct)} | "
            f"2000-12 sum {a.pct.sum():+.0f}% | 2013-now sum {b.pct.sum():+.0f}%"]

rules = {1: "Rule 1 structure long-only", 2: "Rule 2 structure long/short", 3: "Rule 3 SMA50>SMA200 long"}
nq = load("NQ=F")
bh = (nq.Open.iloc[-1] - nq.Open.iloc[0]) * NQ_MULT - NQ_COST
bh_a = (nq.Open[nq.index < SPLIT].iloc[-1] - nq.Open.iloc[0]) * NQ_MULT
bh_b = (nq.Open.iloc[-1] - nq.Open[nq.index >= SPLIT].iloc[0]) * NQ_MULT
bh_eq = (nq.Open - nq.Open.iloc[0]) * NQ_MULT
lines = [f"NQ=F {nq.index[0].date()} to {nq.index[-1].date()} ({len(nq)} days). Continuous contract, roll gaps NOT adjusted.",
         f"Signal at close, trade next open. Cost NQ ${NQ_COST:.0f}/RT, MNQ ${MNQ_COST:.0f}/RT (assumption). Split {SPLIT}.",
         f"Buy & hold 1 NQ: total ${bh:+,.0f} (2000-12 ${bh_a:+,.0f}, 2013-now ${bh_b:+,.0f}), "
         f"max DD ${(bh_eq - bh_eq.cummax()).min():,.0f}", ""]
verdicts = []
for k, name in rules.items():
    out, ok = report_nq(name, nq, positions(nq, k)); lines += out; verdicts.append(f"{name}: {'YES' if ok else 'NO'}")
qqq = load("QQQ")
qeq = qqq.Open / qqq.Open.iloc[0]
lines += [f"QQQ cross-check ({qqq.index[0].date()} to {qqq.index[-1].date()}, % of price, cost {QQQ_COST_PCT}%/RT; "
          f"buy&hold CAGR {(qeq.iloc[-1]**(252/len(qeq))-1)*100:+.1f}% maxDD {(qeq/qeq.cummax()-1).min()*100:.0f}%):"]
for k, name in rules.items(): lines += report_qqq(name, qqq, positions(qqq, k))
lines += ["", "VERDICTS: " + " | ".join(verdicts)]
txt = "\n".join(lines)
print(txt)
open(OUT, "w").write(txt + "\n")
