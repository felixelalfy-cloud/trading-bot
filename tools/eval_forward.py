"""Forward test (paper, no money): virtual Topstep 50K Trading Combine on real NQ futures data.
Playbooks ORB and TREND with the settings LOCKED on 4 Nov 2026 (picked on 26 Aug-30 Sep, tested on Oct: 7/10 and 8/10 passes).
Each playbook runs its own virtual evaluation: target $3,000, Max Loss Limit $2,000 trailing from the highest end-of-day
balance (breach intraday, stops trailing at $50,000), best day <= 50% of profit, must pass within 10 trading days.
After a pass or fail a new attempt starts the next trading day. Cost per attempt $49 (+$149 activation on a pass).
Runs once per day after the close (GitHub Actions). Writes state/eval_forward.json and logs/eval_forward.md.
"""
import json, os, datetime as dt, numpy as np, pandas as pd, yfinance as yf, warnings; warnings.filterwarnings("ignore")
START_DAY = dt.date(2026, 11, 2)
PT, FEE, SLIP = 2.0, 1.40, 0.25            # MNQ $/pt, $ per contract round turn, pts per side
P = {"ORB": dict(or_end="10:00", cap=40, tgt=3, last="11:30", risk=500),
     "TREND": dict(at="11:00", th=0.2, stopA=0.25, tgt=3, risk=800)}
TGT, MLL, START, DAYS_MAX, PRICE, ACT = 3000, 2000, 50000, 10, 49, 149
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SP, LP = os.path.join(ROOT, "state", "eval_forward.json"), os.path.join(ROOT, "logs", "eval_forward.md")

x = yf.download("NQ=F", period="60d", interval="5m", progress=False, prepost=True)
x.columns = [c[0] if isinstance(c, tuple) else c for c in x.columns]
x.index = x.index.tz_convert("America/New_York"); rth = x.between_time("09:30", "15:55")
BY = {d: g for d, g in rth.groupby(rth.index.date) if len(g) >= 70}
DAYS = sorted(BY)
hm = lambda t: t.strftime("%H:%M")
def atr(d):
    i = DAYS.index(d); ps = DAYS[max(0, i - 10):i]
    return np.mean([BY[p].High.max() - BY[p].Low.min() for p in ps]) if len(ps) >= 5 else None
def vwap(g):
    tp = (g.High + g.Low + g.Close) / 3; v = g.Volume.replace(0, 1); return ((tp * v).cumsum() / v.cumsum()).iloc[-1]
def sig(name, d):
    g = BY[d]; p = P[name]
    if name == "ORB":
        orb = g[g.index.strftime("%H:%M") < p["or_end"]]; hi, lo = orb.High.max(), orb.Low.min()
        aft = g[g.index.strftime("%H:%M") >= p["or_end"]]
        for i in range(len(aft) - 1):
            if hm(aft.index[i]) >= p["last"]: return None
            b = aft.iloc[i]; side = 1 if b.Close > hi else (-1 if b.Close < lo else 0)
            if side:
                e = aft.Open.iloc[i + 1]; st = max(min(abs(e - (lo if side > 0 else hi)), p["cap"]), 10)
                return aft.index[i + 1], side, e, st, p["tgt"] * st
        return None
    a = atr(d)
    if a is None: return None
    pre = g[g.index.strftime("%H:%M") < p["at"]]; aft = g[g.index.strftime("%H:%M") >= p["at"]]
    last = pre.Close.iloc[-1]; mv = (last / g.Open.iloc[0] - 1) * 100; vw = vwap(pre)
    side = 1 if (mv >= p["th"] and last > vw) else (-1 if (mv <= -p["th"] and last < vw) else 0)
    if not side: return None
    st = p["stopA"] * a; return aft.index[0], side, aft.Open.iloc[0], st, p["tgt"] * st
def play(d, s):
    t, side, e, st, tg = s; aft = BY[d][BY[d].index >= t]; e += side * SLIP
    stop, tgt, mae = e - side * st, e + side * tg, 0
    for ts, b in aft.iterrows():
        mae = max(mae, (e - b.Low) if side > 0 else (b.High - e))
        if hm(ts) >= "15:55": ex, why = b.Open, "time"; break
        if (side > 0 and b.Low <= stop) or (side < 0 and b.High >= stop): ex, why = stop, "stop"; break
        if (side > 0 and b.High >= tgt) or (side < 0 and b.Low <= tgt): ex, why = tgt, "target"; break
    else: ex, why, ts = aft.Close.iloc[-1], "time", aft.index[-1]
    ex -= side * SLIP
    return dict(t_in=hm(t), t_out=hm(ts), side="LONG" if side > 0 else "SHORT", entry=round(e, 2), exit=round(ex, 2),
                stop_pts=round(st, 1), pts=round(side * (ex - e), 2), mae=min(mae, st + 2 * SLIP), why=why)
def new_attempt(n, d): return dict(no=n, start=str(d), days=0, bal=START, peak=START, best=0.0, trades=[])
try: S = json.load(open(SP))
except Exception: S = {}
for name in P:
    st = S.get(name) or dict(done_days=[], attempts=[], cur=None, cost=0, passes=0, fails=0)
    for d in [d for d in DAYS if d >= START_DAY and str(d) not in st["done_days"]]:
        if d == DAYS[-1] and dt.datetime.now(tz=x.index.tz).date() == d and dt.datetime.now(tz=x.index.tz).time() < dt.time(16, 5):
            continue                                       # today not finished yet
        if st["cur"] is None: st["cur"] = new_attempt(len(st["attempts"]) + 1, d); st["cost"] += PRICE
        a = st["cur"]; a["days"] += 1; floor = min(a["peak"] - MLL, START); day = 0.0; result = None
        s = sig(name, d)
        if s:
            tr = play(d, s); R = min(P[name]["risk"], 1000, 0.85 * (a["bal"] - floor)); n = min(50, int(R / (tr["stop_pts"] * PT)))
            if n >= 1:
                pnl = n * tr["pts"] * PT - n * FEE; worst = a["bal"] - n * tr["mae"] * PT - n * FEE
                a["trades"].append(dict(date=str(d), **{k: v for k, v in tr.items() if k != "mae"}, mnq=n, pnl=round(pnl, 2)))
                if worst <= floor: a["bal"] = min(a["bal"] + pnl, worst); result = f"FAIL: Max Loss Limit hit intraday {d}"
                else: a["bal"] += pnl; day = pnl
        if not result:
            a["peak"] = max(a["peak"], a["bal"]); a["best"] = max(a["best"], day); prof = a["bal"] - START
            if prof >= TGT and a["best"] <= 0.5 * prof: result = f"PASS in {a['days']} days"
            elif a["days"] >= DAYS_MAX: result = f"FAIL: 10 days over, profit ${prof:,.0f}"
        if result:
            a["result"] = result; a["end"] = str(d); st["attempts"].append(a); st["cur"] = None
            if result.startswith("PASS"): st["passes"] += 1; st["cost"] += ACT
            else: st["fails"] += 1
        st["done_days"].append(str(d))
    S[name] = st
S["updated"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes")
os.makedirs(os.path.dirname(SP), exist_ok=True); json.dump(S, open(SP, "w"), indent=1)
L = ["# Virtual Topstep 50K evaluation - forward test (paper, no money)", f"Updated {S['updated']} UTC. Start {START_DAY}. Rules locked 4 Nov 2026.", ""]
for name in P:
    st = S[name]; L.append(f"## {name}: {st['passes']} passed, {st['fails']} failed, virtual cost ${st['cost']}")
    cur = st["cur"]
    if cur: L.append(f"- Current attempt #{cur['no']} (since {cur['start']}): day {cur['days']}/10, profit ${cur['bal']-START:,.0f}, best day ${cur['best']:,.0f}, max-loss floor ${min(cur['peak']-MLL, START):,.0f}")
    for a in st["attempts"][-5:]: L.append(f"- Attempt #{a['no']} {a['start']} -> {a['end']}: {a['result']} (profit ${a['bal']-START:,.0f})")
    tl = (cur["trades"] if cur else []) + [t for a in st["attempts"][-1:] for t in a["trades"]]
    for t in tl[-5:]: L.append(f"  - {t['date']} {t['side']} {t['mnq']} MNQ {t['t_in']}-{t['t_out']} {t['pts']:+.1f} pts = ${t['pnl']:+,.0f} ({t['why']})")
    L.append("")
os.makedirs(os.path.dirname(LP), exist_ok=True); open(LP, "w").write("\n".join(L)); print("\n".join(L))
