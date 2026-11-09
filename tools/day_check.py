"""Day check for Felix's eval plan v3 (MNQ, Top One 50K). Usage: python tools/day_check.py [YYYY-MM-DD]
Prints for that NY trading day: 10-day range, stop, MNQ count, bracket ticks, and the TREND-A (10:30 NY = 16:30 Berlin)
and TREND11 (11:00 NY = 17:00 Berlin) decisions with the v3 chop filters, plus how each trade would have ended.
Data: yfinance NQ=F 5-min (can lag ~10-15 min; fine after the fact). VWAP is anchored at 9:30 NY (RTH), like the plan.
"""
import sys, datetime as dt, numpy as np, pandas as pd, yfinance as yf

PT, RISK, COST = 2.0, 750, 2.4
x = yf.download("NQ=F", period="30d", interval="5m", progress=False, auto_adjust=False)
x.columns = [c[0] for c in x.columns]; x.index = x.index.tz_convert("America/New_York")
r = x.between_time("09:30", "15:55")
days = {d: g for d, g in r.groupby(r.index.date) if len(g) >= 12}
D = sorted(days)
want = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else D[-1]
if want not in days: sys.exit(f"No RTH data for {want}. Available: {D[-5:]}")
k = D.index(want); g = days[want]
full = [d for d in D[:k] if len(days[d]) >= 70][-10:]
atr = np.mean([days[d].High.max() - days[d].Low.min() for d in full]); stop = 0.25 * atr
n = int(RISK // (stop * PT)); tick = lambda pts: int(round(pts / 0.25))
tp = (g.High + g.Low + g.Close) / 3; v = g.Volume.replace(0, np.nan).fillna(1); vw = (tp * v).cumsum() / v.cumsum()
o = g.Open.iloc[0]; t = [ts.strftime("%H:%M") for ts in g.index]

print(f"=== {want} (NY) | 10-day range {atr:.0f} pts -> stop {stop:.0f} pts = {tick(stop)} ticks | {n} MNQ at $750 "
      f"(risk ${n*stop*PT:,.0f}) | targets: TREND-A {2*stop:.0f} pts = {tick(2*stop)} ticks, TREND11 {3*stop:.0f} pts = {tick(3*stop)} ticks")

def outcome(i, side, tgt_r):
    e = g.Open.iloc[i]; st = e - side * stop; tg = e + side * tgt_r * stop
    for j in range(i, len(g)):
        if (side > 0 and g.Low.iloc[j] <= st) or (side < 0 and g.High.iloc[j] >= st): return e, st, "STOP", t[j]
        if (side > 0 and g.High.iloc[j] >= tg) or (side < 0 and g.Low.iloc[j] <= tg): return e, tg, "TARGET", t[j]
    return e, g.Close.iloc[-1], "CLOSE (flat 15:55 NY)", t[-1]

lost = False
for name, at, tgt_r in (("TREND-A", "10:30", 2), ("TREND11", "11:00", 3)):
    if at not in t: print(f"{name}: no data yet for {at} NY"); continue
    i = t.index(at); c = g.Close.iloc[:i].values; vv = vw.iloc[:i].values; mv = c[-1] / o - 1
    er = abs(c[-1] - o) / max(np.abs(np.diff(np.r_[o, c])).sum(), 1e-9)
    sd = np.sign(c - vv); sd = sd[sd != 0]; crosses = int((np.diff(sd) != 0).sum())
    pos = "above" if c[-1] > vv[-1] else "below"
    if name == "TREND-A":
        side = 1 if (mv >= 0.004 and c[-1] > vv[-1]) else (-1 if (mv <= -0.004 and c[-1] < vv[-1]) else 0)
        why = f"move {mv*100:+.2f}% (need +-0.40%), price {pos} VWAP, VWAP crosses {crosses} (max 2), ER {er:.2f} (info)"
        if side and crosses > 2: side = 0; why += " -> FILTERED (chop)"
    else:
        side = 1 if (c[-1] > o and c[-1] > vv[-1]) else (-1 if (c[-1] < o and c[-1] < vv[-1]) else 0)
        why = f"price {'above' if c[-1] > o else 'below'} open, {pos} VWAP, VWAP crosses {crosses} (max 4)"
        if side and crosses > 4: side = 0; why += " -> FILTERED (chop)"
        if side and lost: side = 0; why += " -> NO (TREND-A already lost today)"
    if not side: print(f"{name} {at} NY: NO TRADE | {why}"); continue
    e, ex, how, tx = outcome(i, side, tgt_r); pnl = n * side * (ex - e) * PT - n * COST
    lost |= pnl < 0
    print(f"{name} {at} NY: {'BUY' if side > 0 else 'SELL'} {n} MNQ @ ~{e:.0f}, stop {e - side*stop:.0f}, target {e + side*tgt_r*stop:.0f} | {why}"
          f" | result: {how} at {tx} NY, ${pnl:+,.0f}")
