"""Forward paper test of Felix's evaluation PLAN (no money): ORB30 + TREND11 on NQ 5-min,
Top One Futures Elite Access 50K rules. Started 5 Nov 2026. Runs after the US close.
Rules: $3,000 target, $2,000 EOD trailing max loss (never touched intraday, stops at 50,100),
no daily loss limit, max 30 MNQ. Plan: $750 risk, done after 1st loss, size <= room-150, flat 15:55 NY.
Each attempt = up to 10 trading days; a new attempt starts after a pass/breach/timeout.
Writes state/plan_forward.json and logs/plan_forward.md."""
import json, os, datetime as dt, numpy as np, pandas as pd, yfinance as yf
PT, COST, MAXC, START, TARGET, DD, LOCK, RISK, BUF, W = 2.0, 2.4, 30, 50000, 3000, 2000, 50100, 750, 150, 10
FIRST = dt.date(2026, 11, 5)
S = "state/plan_forward.json"; L = "logs/plan_forward.md"
x = yf.download("NQ=F", period="60d", interval="5m", progress=False, auto_adjust=False)
x.columns = [c[0] for c in x.columns]; x.index = x.index.tz_convert("America/New_York")
r = x.between_time("09:30", "15:55")
days = {d: g for d, g in r.groupby(r.index.date) if len(g) >= 70}
D = sorted(days)
rng = {d: g.High.max() - g.Low.min() for d, g in days.items()}

def vwap(g):
    tp = (g.High + g.Low + g.Close) / 3; v = g.Volume.replace(0, np.nan).fillna(1)
    return (tp * v).cumsum() / v.cumsum()

def run(g, i, side, stop, tgt):
    worst = g.Open.iloc[i]
    for j in range(i, len(g)):
        b = g.iloc[j]
        if (side > 0 and b.Low <= stop) or (side < 0 and b.High >= stop):
            f = (min(stop, b.Open) if side > 0 else max(stop, b.Open)) if j > i else stop
            return f, f, g.index[j]
        worst = min(worst, b.Low) if side > 0 else max(worst, b.High)
        if (side > 0 and b.High >= tgt) or (side < 0 and b.Low <= tgt): return tgt, worst, g.index[j]
    return g.Close.iloc[-1], worst, g.index[-1]

def signals(d):
    g = days[d]; k = D.index(d); atr = np.mean([rng[p] for p in D[max(0, k - 10):k]]); out = []
    t = [ts.strftime("%H:%M") for ts in g.index]
    hi, lo = g.High.iloc[:6].max(), g.Low.iloc[:6].min(); mid = (hi + lo) / 2
    for i in range(6, t.index("12:00")):
        c = g.Close.iloc[i]
        if c > hi or c < lo:
            side = 1 if c > hi else -1; e = g.Open.iloc[i + 1]
            if abs(e - mid) >= 5:
                ex, w, te = run(g, i + 1, side, mid, e + side * 2 * abs(e - mid))
                out.append(dict(setup="ORB30", t=t[i + 1], side=side, entry=e, stop=mid, exit=ex, worst=w, t_exit=te.strftime("%H:%M")))
            break
    i = t.index("11:00"); c = g.Close.iloc[i - 1]; v = vwap(g).iloc[i - 1]; o = g.Open.iloc[0]
    side = 1 if (c > o and c > v) else (-1 if (c < o and c < v) else 0)
    if side:
        e = g.Open.iloc[i]; st = 0.25 * atr
        ex, w, te = run(g, i, side, e - side * st, e + side * 3 * st)
        out.append(dict(setup="TREND11", t="11:00", side=side, entry=e, stop=e - side * st, exit=ex, worst=w, t_exit=te.strftime("%H:%M")))
    return sorted(out, key=lambda z: z["t"])

st = json.load(open(S)) if os.path.exists(S) else dict(done_days=[], attempts=[], cur=None)
for d in [d for d in D if d >= FIRST and str(d) not in st["done_days"] and d < dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).date() + dt.timedelta(days=1)]:
    if d == D[-1] and dt.datetime.now(tz=x.index.tz).time() < dt.time(16, 0) and d == dt.datetime.now(tz=x.index.tz).date(): break
    a = st["cur"] or dict(no=len(st["attempts"]) + 1, start=str(d), days=0, bal=START, hic=START, floor=START - DD, trades=[])
    a["days"] += 1; losses = 0; res = None
    for s in signals(d):
        if losses >= 1: break
        sp = abs(s["entry"] - s["stop"]); per = sp * PT + COST
        c = min(int(RISK // per), int((a["bal"] - a["floor"] - BUF) // per), MAXC)
        if c < 1: continue
        if a["bal"] - abs(s["entry"] - s["worst"]) * PT * c <= a["floor"]: res = "BREACH"; break
        pnl = s["side"] * (s["exit"] - s["entry"]) * PT * c - COST * c
        a["bal"] += pnl; losses += pnl < 0
        a["trades"].append(f"{d} {s['setup']} {'LONG' if s['side']>0 else 'SHORT'} {c} MNQ {s['t']}-{s['t_exit']} NY ${pnl:+,.0f}")
        if a["bal"] - START >= TARGET: res = "PASS"; break
    a["hic"] = max(a["hic"], a["bal"]); a["floor"] = max(a["floor"], min(a["hic"] - DD, LOCK))
    if not res and a["days"] >= W: res = "TIMEOUT (10 days)"
    if res: a["result"] = res; a["end"] = str(d); st["attempts"].append(a); st["cur"] = None
    else: st["cur"] = a
    st["done_days"].append(str(d))
json.dump(st, open(S, "w"), indent=1, default=str)
lines = ["# Plan forward test: ORB30 + TREND11, Top One 50K rules (paper, no money)", f"Updated {dt.datetime.now():%Y-%m-%d %H:%M} UTC. Started {FIRST}.", ""]
n = len(st["attempts"]); p = sum(a["result"] == "PASS" for a in st["attempts"]); b = sum(a["result"] == "BREACH" for a in st["attempts"])
lines.append(f"Finished attempts: {n} | passed {p} | breached {b} | timed out {n-p-b}")
if st["cur"]:
    c = st["cur"]; lines.append(f"Current attempt #{c['no']} (since {c['start']}): day {c['days']}/10, profit ${c['bal']-START:+,.0f}, max-loss line ${c['floor']:,.0f}")
for a in st["attempts"][::-1][:5] + ([st["cur"]] if st["cur"] else []):
    lines.append(f"\n## Attempt #{a['no']} {a.get('result','running')}"); lines += [f"- {t}" for t in a["trades"]]
os.makedirs("logs", exist_ok=True); open(L, "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
