"""Forward paper test of Felix's evaluation PLAN (no money): ORB30 + TREND11 on NQ 5-min,
Top One Futures Elite Access 50K rules. Started 5 Nov 2026. Runs after the US close.
Rules: $3,000 target, $2,000 EOD trailing max loss (never touched intraday, stops at 50,100),
no daily loss limit, max 30 MNQ. Plan: $750 risk, done after 1st loss, size <= room-150, flat 15:55 NY.
6 Nov 2026: bar-by-bar version (no look-ahead; both trades can be open at once).
Each attempt = up to 10 trading days; a new attempt starts after a pass/breach/timeout.
Writes state/plan_forward.json and logs/plan_forward.md."""
import json, os, datetime as dt, numpy as np, pandas as pd, yfinance as yf
PT, COST, MAXC, START, TARGET, DD, LOCK, RISK, BUF, W = 2.0, 2.4, 30, 50000, 3000, 2000, 50100, 750, 150, 10
FIRST = dt.date(2026, 11, 5)
VAR = os.environ.get("PLAN", "v1")   # v1 = ORB30 + TREND11 ; v2 = TREND-A (10:30) + TREND11 (added 6 Nov 2026)
SUF = "" if VAR == "v1" else "_" + VAR
if VAR == "v2live":   # 9 Nov 2026: exact shadow of Felix's REAL eval (bought 9 Nov): same rules as v2, attempt starts 9 Nov
    VAR, FIRST = "v2", dt.date(2026, 11, 9)
if VAR == "v3s":      # 9 Nov 2026: eye-countable version he trades: TREND-A only if <= 2 VWAP crosses by 10:30, TREND11 only if <= 4 by 11:00
    FIRST = dt.date(2026, 11, 9)
if VAR == "v4b":      # 15 Nov 2026 (night worker, research/worker/bold*.py): BOLD play for a no-edge world. One trade/day at 10:30 NY,
    FIRST = dt.date(2026, 11, 16)   # side = 9:30->10:30 move, stop 0.25 x range, risk min($1,500, room-150), target = whatever is left to +$3,000.
if VAR == "v4p":      # 16 Nov 2026 (night worker, research/worker/bold_preclass.py): same BOLD play but entry 09:45 NY = 15:45 Berlin,
    FIRST = dt.date(2026, 11, 16)   # BEFORE his 16:00-18:00 classes (bracket order, no watching). 10-yr pass 35-39% at 10d like 10:30.
BOLD_T = "09:45" if VAR == "v4p" else "10:30"
BOLD = VAR in ("v4b", "v4p")
if VAR == "v3":       # 9 Nov 2026: v2 + chop filters (TREND-A only if efficiency ratio >= 0.36; TREND11 only if <= 4 VWAP crosses)
    FIRST = dt.date(2026, 11, 9)
# 10 Nov 2026 (audit): Elite ACCESS Static = max-loss line fixed at $48,000 for the whole eval (checked in real time), and the firm
# gives 30 calendar days (~21 trading days). Applies to the variants that shadow the real eval; v1/v2 keep the old trailing rule for comparison.
STATIC = SUF in ("_v2live", "_v3", "_v3s", "_v4b", "_v4p")
if STATIC: W = 21
S = f"state/plan_forward{SUF}.json"; L = f"logs/plan_forward{SUF}.md"
TITLE = "v4p = BOLD pre-class: 1 trade/day 09:45 NY (15:45 Berlin) with the morning move, risk min($1,500, room-150), target = rest of the +$3,000" if VAR == "v4p" else "v4b = BOLD: 1 trade/day 10:30 NY with the morning move, risk min($1,500, room-150), target = rest of the +$3,000" if VAR == "v4b" else "v3s = v2 + VWAP-cross filters (TREND-A <=2, TREND11 <=4) = the version Felix trades" if VAR == "v3s" else "v3 = v2 + chop filters (TREND-A only if ER>=0.36, TREND11 only if <=4 VWAP crosses)" if VAR == "v3" else "ORB30 + TREND11" if VAR == "v1" else ("TREND-A 10:30 + TREND11 (v2: ORB30 dropped, no edge over 10 years)" + (" | SHADOW of the real eval started 9 Nov" if SUF == "_v2live" else ""))
x = yf.download("NQ=F", period="60d", interval="5m", progress=False, auto_adjust=False)
x.columns = [c[0] for c in x.columns]; x.index = x.index.tz_convert("America/New_York")
r = x.between_time("09:30", "15:55")
days = {d: g for d, g in r.groupby(r.index.date) if len(g) >= 70}
D = sorted(days)
rng = {d: g.High.max() - g.Low.min() for d, g in days.items()}

def vwap(g):
    tp = (g.High + g.Low + g.Close) / 3; v = g.Volume.replace(0, np.nan).fillna(1)
    return (tp * v).cumsum() / v.cumsum()

def day_sim(d, bal, floor):
    """Bar-by-bar, no look-ahead. Both setups can be open at the same time (ORB is often still open at 11:00).
    'Done after first loss' only blocks NEW entries after a loss has actually happened.
    Size uses only what is known at entry: room = balance - floor - $150 - open risk of the other trade.
    Breach check: all open trades at their worst price in the same bar."""
    g = days[d]; k = D.index(d); atr = np.mean([rng[p] for p in D[max(0, k - 10):k]]); t = [ts.strftime("%H:%M") for ts in g.index]
    hi, lo = g.High.iloc[:6].max(), g.Low.iloc[:6].min(); mid = (hi + lo) / 2; o = g.Open.iloc[0]; vw = vwap(g)
    pos, log = [], []; lost = orb_done = False; i12 = t.index("12:00")
    def enter(name, side, e, stp, tg, i):
        per = abs(e - stp) * PT + COST; room = bal - floor - BUF - sum(abs(p["e"] - p["st"]) * PT * p["c"] for p in pos)
        c = min(int(RISK // per), int(room // per), MAXC)
        if c >= 1: pos.append(dict(n=name, s=side, e=e, st=stp, tg=tg, c=c, t=t[i]))
        else: log.append(f"{d} {name} {'LONG' if side>0 else 'SHORT'} skipped (stop {abs(e-stp):.0f} pts too wide for size rule)")
    for i in range(len(g)):
        b = g.iloc[i]
        if not BOLD and not lost and t[i] == "11:00":
            c_, v = g.Close.iloc[i - 1], vw.iloc[i - 1]; side = 1 if (c_ > o and c_ > v) else (-1 if (c_ < o and c_ < v) else 0)
            if side and VAR in ("v3", "v3s"):
                cc, vv = g.Close.iloc[:i].values, vw.iloc[:i].values; sd = np.sign(cc - vv)
                if int((np.diff(sd) != 0).sum()) > 4: log.append(f"{d} TREND11 skipped (chop filter: >4 VWAP crosses)"); side = 0
            if side: s_ = 0.25 * atr; enter("TREND11", side, b.Open, b.Open - side * s_, b.Open + side * 3 * s_, i)
        if BOLD and t[i] == BOLD_T:
            side = 1 if g.Close.iloc[i - 1] >= o else -1; s_ = 0.25 * atr; per = s_ * PT + COST
            c = min(int(min(1500, bal - floor - BUF) // per), MAXC)
            if c >= 1 and bal - START < TARGET:
                tgd = (TARGET - (bal - START) + c * COST + 10) / (c * PT)   # +$10 so rounding never leaves it $1 short
                pos.append(dict(n="BOLD", s=side, e=b.Open, st=b.Open - side * s_, tg=b.Open + side * tgd, c=c, t=t[i]))
            else: log.append(f"{d} BOLD skipped (room too small)")
        if VAR in ("v2", "v3", "v3s") and not lost and t[i] == "10:30":
            # TREND-A: at 10:30 NY, move from the open >= 0.4% and price on that side of VWAP; stop 0.25 x range, 2R
            c_, v = g.Close.iloc[i - 1], vw.iloc[i - 1]; mv = c_ / o - 1
            side = 1 if (mv >= 0.004 and c_ > v) else (-1 if (mv <= -0.004 and c_ < v) else 0)
            if side and VAR == "v3":
                cc = g.Close.iloc[:i].values; er = abs(cc[-1] - o) / max(np.abs(np.diff(np.r_[o, cc])).sum(), 1e-9)
                if er < 0.36: log.append(f"{d} TREND-A skipped (chop filter: ER {er:.2f} < 0.36)"); side = 0
            if side and VAR == "v3s":
                cc, vv = g.Close.iloc[:i].values, vw.iloc[:i].values; sd = np.sign(cc - vv)
                if int((np.diff(sd) != 0).sum()) > 2: log.append(f"{d} TREND-A skipped (chop filter: >2 VWAP crosses)"); side = 0
            if side: s_ = 0.25 * atr; enter("TREND-A", side, b.Open, b.Open - side * s_, b.Open + side * 2 * s_, i)
        if VAR == "v1" and not lost and not orb_done and 6 <= i - 1 < i12:
            cp = g.Close.iloc[i - 1]
            if cp > hi or cp < lo:
                orb_done = True; side = 1 if cp > hi else -1; e = b.Open
                if abs(e - mid) >= 5: enter("ORB30", side, e, mid, e + side * 2 * abs(e - mid), i)
        un = sum((max(min(b.Low, p["e"]), p["st"]) - p["e"]) * PT * p["c"] if p["s"] > 0 else (p["e"] - min(max(b.High, p["e"]), p["st"])) * PT * p["c"] for p in pos)
        if pos and bal + un - COST * sum(p["c"] for p in pos) <= floor: return bal, log, "BREACH"
        for p in list(pos):
            ex = None
            if (p["s"] > 0 and b.Low <= p["st"]) or (p["s"] < 0 and b.High >= p["st"]): ex = min(p["st"], b.Open) if p["s"] > 0 else max(p["st"], b.Open)
            elif (p["s"] > 0 and b.High >= p["tg"]) or (p["s"] < 0 and b.Low <= p["tg"]): ex = p["tg"]
            elif i == len(g) - 1: ex = b.Close
            if ex is not None:
                pnl = p["s"] * (ex - p["e"]) * PT * p["c"] - COST * p["c"]; bal += pnl; pos.remove(p); lost |= pnl < 0
                log.append(f"{d} {p['n']} {'LONG' if p['s']>0 else 'SHORT'} {p['c']} MNQ {p['t']}-{t[i]} NY ${pnl:+,.0f}")
        if not pos and bal - START >= TARGET: return bal, log, "PASS"
    return bal, log, None

st = json.load(open(S)) if os.path.exists(S) else dict(done_days=[], attempts=[], cur=None)
for d in [d for d in D if d >= FIRST and str(d) not in st["done_days"] and d < dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).date() + dt.timedelta(days=1)]:
    if d == D[-1] and dt.datetime.now(tz=x.index.tz).time() < dt.time(16, 0) and d == dt.datetime.now(tz=x.index.tz).date(): break
    if STATIC and st["cur"]: st["cur"]["floor"] = START - DD
    a = st["cur"] or dict(no=len(st["attempts"]) + 1, start=str(d), days=0, bal=START, hic=START, floor=START - DD, trades=[])
    a["days"] += 1
    a["bal"], lg, res = day_sim(d, a["bal"], a["floor"]); a["trades"] += lg
    a["hic"] = max(a["hic"], a["bal"]); a["floor"] = (START - DD) if STATIC else max(a["floor"], min(a["hic"] - DD, LOCK))
    if not res and a["days"] >= W: res = f"TIMEOUT ({W} days)"
    if res: a["result"] = res; a["end"] = str(d); st["attempts"].append(a); st["cur"] = None
    else: st["cur"] = a
    st["done_days"].append(str(d))
if STATIC and st["cur"]: st["cur"]["floor"] = START - DD
json.dump(st, open(S, "w"), indent=1, default=str)
lines = [f"# Plan forward test: {TITLE}, Top One 50K rules (paper, no money)", f"Updated {dt.datetime.now():%Y-%m-%d %H:%M} UTC. Started {FIRST}.", ""]
n = len(st["attempts"]); p = sum(a["result"] == "PASS" for a in st["attempts"]); b = sum(a["result"] == "BREACH" for a in st["attempts"])
lines.append(f"Finished attempts: {n} | passed {p} | breached {b} | timed out {n-p-b}")
if st["cur"]:
    c = st["cur"]; lines.append(f"Current attempt #{c['no']} (since {c['start']}): day {c['days']}/{W}, profit ${c['bal']-START:+,.0f}, max-loss line ${c['floor']:,.0f}")
for a in st["attempts"][::-1][:5] + ([st["cur"]] if st["cur"] else []):
    lines.append(f"\n## Attempt #{a['no']} {a.get('result','running')}"); lines += [f"- {t}" for t in a["trades"]]
os.makedirs("logs", exist_ok=True); open(L, "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
