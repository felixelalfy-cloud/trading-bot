"""Virtual Topstep 50K evaluations on real NQ futures data (paper, no money). Runs daily after the close.
Accounts:
  ORB, TREND  fixed playbooks, settings LOCKED 4 Nov 2026 (picked on 26 Aug-30 Sep; Oct test 7/10 and 8/10 passes)
  CLAUDE      trades Claude's own NQ ideas from ideas/nq/<YYYY-MM-DD>.json (written by the market-watch task during the day).
              Fills use only 5-min candles that START after the idea was written (no look-ahead).
Rules (Topstep 50K Trading Combine, Standard Path): target $3,000; Max Loss Limit $2,000 trailing from the highest
end-of-day balance (breach counts intraday, stops trailing at $50,000); best day <= 50% of profit; pass within 10
trading days (Felix's rule). Flat by 15:55 ET. After pass/fail a new attempt starts. Cost $49/attempt + $149 per pass.
MNQ = $2/point, $1.40 fees per contract round turn, 1 tick (0.25 pt) slippage per side.
"""
import json, os, glob, datetime as dt, numpy as np, pandas as pd, yfinance as yf, warnings; warnings.filterwarnings("ignore")
START_DAY = {"ORB": dt.date(2026, 11, 2), "TREND": dt.date(2026, 11, 2), "CLAUDE": dt.date(2026, 11, 5), "ORBG": dt.date(2026, 11, 19), "SIGG": dt.date(2026, 11, 24)}
PT, FEE, SLIP = 2.0, 1.40, 0.25
# ORBG (19 Nov 2026, forward test only): ORB, but only breaks in the same direction as the overnight gap
# (research/orb1119: last 49 days +0.99R vs +0.09R against the gap, better in both halves; small sample).
P = {"ORB": dict(or_end="10:00", cap=40, tgt=3, last="11:30", risk=500),
     "ORBG": dict(or_end="10:00", cap=40, tgt=3, last="11:30", risk=500, gap=True),
     # SIGG (24 Nov 2026, forward test only): tools/eval_signal.py ORB30 (stop = range middle, 2R, breaks until 11:55, $600) only WITH the gap.
     # research/worker/signal_gate*.py: against-gap ORB30 -0.12R NQ 2015-25 (1/11 yrs, t-3.4), -0.16R ES 2020-24; with-gap +0.04R NQ, +0.22R ES (5/5 yrs).
     "SIGG": dict(or_end="10:00", mid=True, tgt=2, last="12:00", risk=600, gap=True, minpts=5),
     "TREND": dict(at="11:00", th=0.2, stopA=0.25, tgt=3, risk=800)}
TGT, MLL, START, DAYS_MAX, PRICE, ACT, DLL = 3000, 2000, 50000, 10, 49, 149, 1000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SP, LP = os.path.join(ROOT, "state", "eval_forward.json"), os.path.join(ROOT, "logs", "eval_forward.md")
NY = "America/New_York"

x = yf.download("NQ=F", period="60d", interval="5m", progress=False, prepost=True)
x.columns = [c[0] if isinstance(c, tuple) else c for c in x.columns]
x.index = x.index.tz_convert(NY); rth = x.between_time("09:30", "15:55")
BY = {d: g for d, g in rth.groupby(rth.index.date) if len(g) >= 70}
DAYS = sorted(BY)
hm = lambda t: t.strftime("%H:%M")
def atr(d):
    i = DAYS.index(d); ps = DAYS[max(0, i - 10):i]
    return np.mean([BY[p].High.max() - BY[p].Low.min() for p in ps]) if len(ps) >= 5 else None
def vwap(g):
    tp = (g.High + g.Low + g.Close) / 3; v = g.Volume.replace(0, 1); return ((tp * v).cumsum() / v.cumsum()).iloc[-1]

def manage(d, t_fill, side, e, stop, tgt):
    """e already includes slippage. Walk candles from the fill candle. Returns exit info."""
    aft = BY[d][BY[d].index >= t_fill]; mae = 0
    for ts, b in aft.iterrows():
        mae = max(mae, (e - b.Low) if side > 0 else (b.High - e))
        if hm(ts) >= "15:55": return b.Open - side * SLIP, ts, "15:55 close", mae
        if (side > 0 and b.Low <= stop) or (side < 0 and b.High >= stop): return stop - side * SLIP, ts, "stop", min(mae, abs(e - stop) + SLIP)
        if tgt and ((side > 0 and b.High >= tgt) or (side < 0 and b.Low <= tgt)): return tgt - side * SLIP, ts, "target", mae
    return aft.Close.iloc[-1] - side * SLIP, aft.index[-1], "15:55 close", mae

def fixed_signal(name, d):
    g = BY[d]; p = P[name]
    if name in ("ORB", "ORBG", "SIGG"):
        orb = g[g.index.strftime("%H:%M") < p["or_end"]]; hi, lo = orb.High.max(), orb.Low.min()
        aft = g[g.index.strftime("%H:%M") >= p["or_end"]]
        for i in range(len(aft) - 1):
            if hm(aft.index[i]) >= p["last"]: return []
            b = aft.iloc[i]; side = 1 if b.Close > hi else (-1 if b.Close < lo else 0)
            if side and p.get("gap"):
                j = DAYS.index(d)
                if j == 0: return []
                gap = g.Open.iloc[0] - BY[DAYS[j - 1]].Close.iloc[-1]
                if np.sign(gap) != side: return []
            if side:
                e = aft.Open.iloc[i + 1]
                if p.get("mid"):
                    st = abs(e - (hi + lo) / 2)
                    if st < p.get("minpts", 5) or np.sign(e - (hi + lo) / 2) != side: return []
                else:
                    st = max(min(abs(e - (lo if side > 0 else hi)), p["cap"]), 10)
                return [dict(t=aft.index[i + 1], side=side, entry=e, stop_pts=st, tgt_pts=p["tgt"] * st, risk=p["risk"], reason="ORB rule")]
        return []
    a = atr(d)
    if a is None: return []
    pre = g[g.index.strftime("%H:%M") < p["at"]]; aft = g[g.index.strftime("%H:%M") >= p["at"]]
    last = pre.Close.iloc[-1]; mv = (last / g.Open.iloc[0] - 1) * 100; vw = vwap(pre)
    side = 1 if (mv >= p["th"] and last > vw) else (-1 if (mv <= -p["th"] and last < vw) else 0)
    if not side: return []
    st = p["stopA"] * a
    return [dict(t=aft.index[0], side=side, entry=aft.Open.iloc[0], stop_pts=st, tgt_pts=p["tgt"] * st, risk=p["risk"], reason="TREND rule")]

def claude_ideas(d):
    f = os.path.join(ROOT, "ideas", "nq", f"{d}.json")
    try: J = json.load(open(f))
    except Exception: return []
    out = []
    for i in J.get("ideas", []):
        try:
            w = pd.Timestamp(i["written_at"]); w = w.tz_localize(NY) if w.tzinfo is None else w.tz_convert(NY)
            vu = pd.Timestamp(f"{d} {i.get('valid_until', '15:15')}").tz_localize(NY)
            out.append(dict(id=i.get("id"), written=w, valid=vu, side=1 if i["side"].lower() == "buy" else -1, etype=i.get("entry_type", "market").lower(),
                            price=float(i.get("entry_price") or 0), stop=float(i["stop"]), target=float(i["target"]) if i.get("target") else None,
                            risk=min(float(i.get("risk_usd", 300)), 2000), reason=str(i.get("reason", ""))[:160]))
        except Exception as e:
            print("bad NQ idea", i, e)
    return sorted(out, key=lambda z: z["written"])

def run_day(name, d, a):
    """Simulate one day for account a (dict). Returns (day_pnl, failed_reason or None)."""
    floor = min(a["peak"] - MLL, START); day = 0.0; free_from = None; g = BY[d]
    stopped = set()  # 19 Nov 2026: after a stop-out, no new idea in the same direction that day (no revenge re-entry)
    if name in P:
        cands = fixed_signal(name, d)
    else:
        cands = claude_ideas(d)
    for c in cands:
        if day <= -DLL * 0.6: break                               # self-imposed daily stop (~$600)
        if name in P:
            t_fill, side, e0 = c["t"], c["side"], c["entry"]
            stop, tgt = e0 - side * c["stop_pts"], e0 + side * c["tgt_pts"]
        else:
            start = max(c["written"] + pd.Timedelta(minutes=1), free_from or c["written"])
            bars = g[(g.index >= start) & (g.index <= c["valid"]) & (g.index.strftime("%H:%M") <= "15:15")]
            t_fill = None; side = c["side"]
            if side in stopped:
                a["log"].append(f"{d} {c['id']}: same direction as an earlier stop-out today -> skipped"); continue
            for ts, b in bars.iterrows():
                if c["etype"] == "market": t_fill, e0 = ts, b.Open; break
                if c["etype"] == "limit" and ((side > 0 and b.Low <= c["price"]) or (side < 0 and b.High >= c["price"])):
                    t_fill, e0 = ts, (min(b.Open, c["price"]) if side > 0 else max(b.Open, c["price"])); break
                if c["etype"] == "stop" and ((side > 0 and b.High >= c["price"]) or (side < 0 and b.Low <= c["price"])):
                    t_fill, e0 = ts, (max(b.Open, c["price"]) if side > 0 else min(b.Open, c["price"])); break
            if t_fill is None:
                a["log"].append(f"{d} {c['id']}: not filled"); continue
            stop, tgt = c["stop"], c["target"]
            if (side > 0 and stop >= e0) or (side < 0 and stop <= e0):
                a["log"].append(f"{d} {c['id']}: stop on wrong side of fill {e0:.2f} -> skipped"); continue
        e = e0 + side * SLIP; dist = abs(e - stop)
        R = min(c["risk"], DLL, 0.85 * (a["bal"] + day - floor)); n = min(50, int(R / max(dist * PT, 1e-9)))
        if n < 1:
            one = dist * PT + FEE; room = 0.85 * (a["bal"] + day - floor)
            # 9 Nov 2026: Claude's ideas were all sized below 1 MNQ (risk x X 0.25 vs ~140-pt stops) -> the CLAUDE eval never traded.
            # Round up to 1 MNQ when one contract risks <= $600 and fits the room; otherwise say why it was skipped.
            if one <= min(600.0, room): n = 1; a["log"].append(f"{d} {c.get('id', name)}: risk ${c['risk']:.0f} < 1 MNQ (${one:.0f}) -> rounded up to 1 MNQ")
            else:
                a["log"].append(f"{d} {c.get('id', name)}: size 0 (1 MNQ = ${one:.0f} risk, allowed ${R:.0f}, room ${room:.0f})"); continue
        ex, t_out, why, mae = manage(d, t_fill, side, e, stop, tgt)
        pnl = n * side * (ex - e) * PT - n * FEE
        a["trades"].append(dict(date=str(d), id=c.get("id", name), side="LONG" if side > 0 else "SHORT", mnq=n, t_in=hm(t_fill), t_out=hm(t_out),
                                entry=round(e, 2), exit=round(ex, 2), pts=round(side * (ex - e), 2), pnl=round(pnl, 2), why=why, reason=c["reason"]))
        if a["bal"] + day - n * mae * PT - n * FEE <= floor:
            day += pnl; return day, f"FAIL: Max Loss Limit hit intraday {d}"
        day += pnl; free_from = t_out + pd.Timedelta(minutes=5)
        if why == "stop": stopped.add(side)
    return day, None

def new_attempt(n, d): return dict(no=n, start=str(d), days=0, bal=START, peak=START, best=0.0, trades=[], log=[])
try: S = json.load(open(SP))
except Exception: S = {}
now = pd.Timestamp.now(tz=NY)
for name in ["ORB", "ORBG", "SIGG", "TREND", "CLAUDE"]:
    st = S.get(name) or dict(done_days=[], attempts=[], cur=None, cost=0, passes=0, fails=0)
    for d in [d for d in DAYS if d >= START_DAY[name] and str(d) not in st["done_days"]]:
        if d == now.date() and now.time() < dt.time(16, 5): continue
        if st["cur"] is None: st["cur"] = new_attempt(len(st["attempts"]) + 1, d); st["cost"] += PRICE
        a = st["cur"]; a.setdefault("log", []); a["days"] += 1
        day, result = run_day(name, d, a); a["bal"] += day
        if not result:
            a["peak"] = max(a["peak"], a["bal"]); a["best"] = max(a["best"], day); prof = a["bal"] - START
            if prof >= TGT and a["best"] <= 0.5 * prof: result = f"PASS in {a['days']} days"
            elif a["days"] >= DAYS_MAX: result = f"FAIL: 10 days over, profit ${prof:,.0f}" + (" (best day > 50%)" if prof >= TGT else "")
        if result:
            a["result"] = result; a["end"] = str(d); st["attempts"].append(a); st["cur"] = None
            if result.startswith("PASS"): st["passes"] += 1; st["cost"] += ACT
            else: st["fails"] += 1
        st["done_days"].append(str(d))
    S[name] = st
S["updated"] = now.isoformat(timespec="minutes")
os.makedirs(os.path.dirname(SP), exist_ok=True); json.dump(S, open(SP, "w"), indent=1, default=str)
L = ["# Virtual Topstep 50K evaluations on NQ (paper, no money)", f"Updated {S['updated']} NY.", ""]
for name in ["ORB", "ORBG", "SIGG", "TREND", "CLAUDE"]:
    st = S[name]; cur = st["cur"]
    L.append(f"## {name}: {st['passes']} passed, {st['fails']} failed, virtual cost ${st['cost']}")
    if cur: L.append(f"- Current attempt #{cur['no']} (since {cur['start']}): day {cur['days']}/10, profit ${cur['bal']-START:,.0f}, best day ${cur['best']:,.0f}, floor ${min(cur['peak']-MLL, START):,.0f}")
    for a in st["attempts"][-5:]: L.append(f"- Attempt #{a['no']} {a['start']} -> {a['end']}: {a['result']} (profit ${a['bal']-START:,.0f})")
    tl = (cur["trades"] if cur else []) or [t for a in st["attempts"][-1:] for t in a["trades"]]
    for t in tl[-6:]: L.append(f"  - {t['date']} {t['side']} {t['mnq']} MNQ {t['t_in']}-{t['t_out']} {t['pts']:+.1f} pts = ${t['pnl']:+,.0f} ({t['why']}) {t['reason'][:60]}")
    if cur and cur.get("log"): L += [f"  - note: {m}" for m in cur["log"][-3:]]
    L.append("")
os.makedirs(os.path.dirname(LP), exist_ok=True); open(LP, "w").write("\n".join(L)); print("\n".join(L))
