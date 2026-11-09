"""Live 'which scenario is today?' check for NQ. Usage: python tools/live_analog.py [YYYY-MM-DD]
At the latest checkpoint reached (10:00 / 10:30 / 11:00 / 12:00 NY = 16:00 / 16:30 / 17:00 / 18:00 Berlin) it finds the
100 most similar days in 2015-2025 (gap, move so far, efficiency, VWAP crosses, range so far, distance to VWAP, yesterday,
volatility regime) and prints what happened after that point on those days.
HONEST LIMITS (tested 9 Nov 2026, fit 2015-20, test 2021-25): direction of the rest of the day is ~coin-flip (hit 50-54%,
correlation ~0). Expected remaining RANGE is useful (corr ~0.3). Use it for 'how big can it still get', not 'up or down'.
Data: yfinance NQ=F 5-min, ~10-15 min delayed.
"""
import sys, os, datetime as dt, numpy as np, pandas as pd, yfinance as yf

H = pd.read_csv(os.path.join(os.path.dirname(__file__), "..", "research", "worker", "analog_features.csv.gz"))
FE = ["gap", "mv", "er", "vx", "rr", "dv", "prev", "vr"]
x = yf.download("NQ=F", period="60d", interval="5m", progress=False, auto_adjust=False)
x.columns = [c[0] for c in x.columns]; x.index = x.index.tz_convert("America/New_York")
r = x.between_time("09:30", "15:55")
days = {d: g for d, g in r.groupby(r.index.date) if len(g) >= 1}
D = sorted(days); full = [d for d in D if len(days[d]) >= 70]
want = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else D[-1]
g = days[want]; prior = [d for d in full if d < want]
rng = {d: days[d].High.max() - days[d].Low.min() for d in prior}
atr = np.mean([rng[d] for d in prior[-10:]]); atr60 = np.mean([rng[d] for d in prior[-60:]])
cl = {d: days[d].Close.iloc[-1] for d in prior}
t = [ts.strftime("%H:%M") for ts in g.index]
cks = [c for c in ["10:00", "10:30", "11:00", "12:00"] if c in t]
if not cks: sys.exit(f"{want}: before 10:00 NY (16:00 Berlin) there is no checkpoint yet. Bars so far: {len(g)}")
at = cks[-1]; i = t.index(at); h = g.iloc[:i]
tp = (h.High + h.Low + h.Close) / 3; v = h.Volume.replace(0, np.nan).fillna(1); vw = ((tp * v).cumsum() / v.cumsum()).values
o = h.Open.iloc[0]; c = h.Close.values; sd = np.sign(c - vw); sd = sd[sd != 0]
f = dict(gap=(o - cl[prior[-1]]) / atr, mv=(c[-1] - o) / atr, er=abs(c[-1] - o) / max(np.abs(np.diff(np.r_[o, c])).sum(), 1e-9),
         vx=float((np.diff(sd) != 0).sum()), rr=(h.High.max() - h.Low.min()) / atr, dv=(c[-1] - vw[-1]) / atr,
         prev=(cl[prior[-1]] - cl[prior[-2]]) / atr, vr=atr / atr60)
T = H[H.ck == at]; mu, sdv = T[FE].mean(), T[FE].std()
dd = (((T[FE] - mu) / sdv - (pd.Series(f)[FE].astype(float) - mu) / sdv) ** 2).sum(1)
nb = T.loc[dd.nsmallest(100).index]
print(f"=== {want}, checkpoint {at} NY ({int(at[:2])+6}:{at[3:]} Berlin) | 10-day range {atr:.0f} pts | vol regime {f['vr']:.2f}x")
print(f"Today so far: gap {f['gap']*atr:+.0f} pts, move from open {f['mv']*atr:+.0f} pts, ER {f['er']:.2f}, VWAP crosses {int(f['vx'])}, "
      f"range so far {f['rr']*atr:.0f} pts, price {'above' if f['dv']>0 else 'below'} VWAP by {abs(f['dv'])*atr:.0f} pts")
print(f"100 most similar days (2015-25): rest of day closed UP {100*(nb.fwd>0).mean():.0f}% (coin-flip zone 45-55%), "
      f"median move {nb.fwd.median()*atr:+.0f} pts")
print(f"  expected further room: up ~{nb.up.median()*atr:.0f} pts, down ~{nb.dn.median()*atr:.0f} pts (median); "
      f"big extension (>1x 10-day range either way) on {100*((nb.up>1)|(nb.dn>1)).mean():.0f}% of them")
print("  closest dates:", ", ".join(str(d) for d in nb.assign(dist=dd.loc[nb.index]).sort_values('dist').d.head(5)))
