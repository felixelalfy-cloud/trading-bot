"""NQ futures snapshot for the market-watch task (data ~15 min delayed). Prints JSON.
Includes levels (prev close, opening range 9:30-10:00, VWAP, day high/low, ATR10 = avg RTH range of 10 days),
what the locked ORB/TREND rules say right now, and the CLAUDE virtual Topstep 50K account status."""
import json, os, numpy as np, pandas as pd, yfinance as yf, warnings; warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
x = yf.download("NQ=F", period="20d", interval="5m", progress=False, prepost=True)
x.columns = [c[0] if isinstance(c, tuple) else c for c in x.columns]; x.index = x.index.tz_convert("America/New_York")
rth = x.between_time("09:30", "15:55"); days = sorted(set(rth.index.date)); d = days[-1]; g = rth[rth.index.date == d]
prev = [rth[rth.index.date == p] for p in days[:-1]][-10:]
atr = float(np.mean([p.High.max() - p.Low.min() for p in prev])); pc = float(prev[-1].Close.iloc[-1])
tp = (g.High + g.Low + g.Close) / 3; v = g.Volume.replace(0, 1); vw = float((tp * v).sum() / v.sum())
last = float(g.Close.iloc[-1]); op = float(g.Open.iloc[0]); t = g.index[-1].strftime("%H:%M")
orb = g[g.index.strftime("%H:%M") < "10:00"]
o = dict(as_of=f"{d} {t} NY (~15 min delayed)", last=last, open=op, prev_close=pc, chg_from_open_pct=round((last / op - 1) * 100, 2),
         gap_pct=round((op / pc - 1) * 100, 2), vwap=round(vw, 2), vs_vwap_pts=round(last - vw, 1), day_high=float(g.High.max()), day_low=float(g.Low.min()),
         atr10_pts=round(atr, 1), opening_range=(dict(high=float(orb.High.max()), low=float(orb.Low.min()), complete=t >= "10:00") if len(orb) else None))
sig = []
if o["opening_range"] and o["opening_range"]["complete"]:
    aft = g[g.index.strftime("%H:%M") >= "10:00"]; hi, lo = o["opening_range"]["high"], o["opening_range"]["low"]
    br = aft[(aft.Close > hi) | (aft.Close < lo)]
    if len(br): b = br.iloc[0]; sig.append(f"ORB: first close outside the range at {br.index[0]:%H:%M} -> {'LONG' if b.Close > hi else 'SHORT'} (stop other side, max 40 pts, target 3x)")
    else: sig.append("ORB: no breakout yet" + (" (no new ORB entries after 11:30)" if t >= "11:30" else ""))
if t >= "11:00":
    pre = g[g.index.strftime("%H:%M") < "11:00"]; l = pre.Close.iloc[-1]; mv = (l / op - 1) * 100
    tpp = (pre.High + pre.Low + pre.Close) / 3; vv = pre.Volume.replace(0, 1); w = (tpp * vv).sum() / vv.sum()
    s = "LONG" if mv >= 0.2 and l > w else ("SHORT" if mv <= -0.2 and l < w else "no trade")
    sig.append(f"TREND at 11:00: {s} (move {mv:+.2f}% from open, {'above' if l > w else 'below'} VWAP; stop {0.25*atr:.0f} pts, target 3x)")
o["rule_signals"] = sig
try:
    S = json.load(open(os.path.join(ROOT, "state", "eval_forward.json")))
    out = {}
    for k in ("CLAUDE", "ORB", "TREND"):
        st = S.get(k, {}); c = st.get("cur")
        out[k] = dict(passes=st.get("passes", 0), fails=st.get("fails", 0)) | (dict(day=c["days"], profit=round(c["bal"] - 50000), best_day=round(c["best"]),
                 max_loss_floor=round(min(c["peak"] - 2000, 50000)), room_to_floor=round(c["bal"] - min(c["peak"] - 2000, 50000))) if c else {"attempt": "new one starts with the next trading day"})
    o["virtual_evals_as_of_last_close"] = out
except Exception as e:
    o["virtual_evals_as_of_last_close"] = f"n/a ({e})"
try: o["today_claude_nq_ideas"] = json.load(open(os.path.join(ROOT, "ideas", "nq", f"{d}.json"))).get("ideas", [])
except Exception: o["today_claude_nq_ideas"] = []
print(json.dumps(o, indent=1, default=str))
