"""Score the agent's REGIME calls  (added 16 Nov 2026).  Runs after the US close (eval_forward workflow).

Question: does the agent's event check (tools/regime.py -> ideas/regime.json) ADD anything over the fixed rules?
For every trading day since the start it compares
  BASELINE = the fixed TREND-A rule at full size ($750 risk), no agent
  AGENT    = the same trade x the agent's size_mult, or $0 if the agent switched TREND-A off / flattened
             (the call that counts is the LAST one written before 10:30 NY; no call = normal day)
and keeps the running difference ("agent effect"). It also shows the Claude bot's real paper P&L per regime mode.
TREND-A is simulated on QQQ 5-min candles (same signal as claude_bot.py: 9:30-10:30 move >= 0.40%, right side of
VWAP, <= 2 VWAP crosses; stop 0.25 x 10-day range, target 2R, out at 15:35 NY). R x $750, sleeve cap ignored.
Judge only after 20+ trading days; before that it is noise.
Writes state/regime_score.json and logs/regime_score.md."""
import csv, json, os, datetime as dt
import pandas as pd, yfinance as yf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.environ.get("REGIME_LOG", os.path.join(ROOT, "logs", "regime_log.csv"))
FIRST = dt.date.fromisoformat(os.environ.get("SCORE_FIRST", "2026-11-16"))
RISK, MOVE, MAXX, STOP_ATR, TGT = 750, 0.004, 2, 0.25, 2.0

x = yf.download("QQQ", period="60d", interval="5m", progress=False, auto_adjust=False)
x.columns = [c[0] for c in x.columns]; x.index = x.index.tz_convert("America/New_York")
dd = yf.download("QQQ", period="6mo", interval="1d", progress=False, auto_adjust=False)
dd.columns = [c[0] for c in dd.columns]; dd.index = [i.date() for i in dd.index]
rngpct = (dd.High - dd.Low) / dd.Close
now = dt.datetime.now(x.index.tz)


def trend_a(day, g):
    """-> dict(side, R, exit) or dict(side=None, why)"""
    m = g.between_time("09:30", "10:25")
    prior = rngpct[[d < day for d in rngpct.index]].tail(10)
    if len(m) < 10 or len(prior) < 10:
        return dict(side=None, why="not enough data")
    o, c = float(m.Open.iloc[0]), float(m.Close.iloc[-1])
    tp = (m.High + m.Low + m.Close) / 3; v = m.Volume.clip(lower=1); vw = (tp * v).cumsum() / v.cumsum()
    sg = [s for s in ((m.Close - vw).apply(lambda z: (z > 0) - (z < 0))) if s != 0]
    crosses = sum(1 for a, b in zip(sg, sg[1:]) if a != b); mv = c / o - 1; above = c > float(vw.iloc[-1])
    if crosses > MAXX: return dict(side=None, why=f"{crosses} VWAP crosses")
    side = 1 if (mv >= MOVE and above) else (-1 if (mv <= -MOVE and not above) else 0)
    if not side: return dict(side=None, why=f"move {100*mv:+.2f}% too small / wrong side of VWAP")
    rest = g.between_time("10:30", "15:30")
    if not len(rest): return dict(side=None, why="no bars after 10:30")
    e = float(rest.Open.iloc[0]); dist = e * STOP_ATR * float(prior.mean())
    stop, tgt = e - side * dist, e + side * TGT * dist
    for _, b in rest.iterrows():
        if (side > 0 and b.Low <= stop) or (side < 0 and b.High >= stop): return dict(side=side, R=-1.0, exit="stop")
        if (side > 0 and b.High >= tgt) or (side < 0 and b.Low <= tgt): return dict(side=side, R=TGT, exit="target")
    return dict(side=side, R=round(side * (float(rest.Close.iloc[-1]) - e) / dist, 2), exit="15:35 close")


calls = {}
if os.path.exists(LOG):
    for r in csv.DictReader(open(LOG)):
        calls.setdefault(r["date"], []).append(r)
try: daily = json.load(open(os.path.join(ROOT, "state", "claude_daily.json")))
except Exception: daily = {}

rows, cum_b, cum_a = [], 0.0, 0.0
hist_n, hist_R = 0, 0.0
for day, g in x.groupby(x.index.date):
    if day == now.date() and now.strftime("%H:%M") < "16:00": continue   # day not finished
    if len(g.between_time("09:30", "15:55")) < 70: continue               # half day / bad data
    t = trend_a(day, g)
    if t["side"]: hist_n += 1; hist_R += t["R"]
    if day < FIRST: continue
    cs = calls.get(str(day), [])
    pre = [c for c in cs if c["time_ny"] <= "10:30"]
    call = pre[-1] if pre else None
    size = float(call["size_mult"]) if call else 1.0
    on = (call["plan_ok"] == "1" and call["flatten"] != "1") if call else True
    base = t["R"] * RISK if t["side"] else 0.0
    agent = base * size if on else 0.0
    cum_b += base; cum_a += agent
    last = cs[-1] if cs else None
    rows.append(dict(day=str(day), mode=(call["mode"] if call else "normal (no call)"), size=size, plan_on=on,
                     reason=(call["reason"] if call else ""), signal=("LONG" if t["side"] == 1 else "SHORT" if t["side"] == -1 else "none"),
                     note=(t.get("exit") or t.get("why", "")), base_usd=round(base), agent_usd=round(agent),
                     effect_usd=round(agent - base), day_mode=(last["mode"] if last else "normal (no call)"),
                     claude_bot_usd=daily.get(str(day))))

by = {}
for r in rows:
    if r["claude_bot_usd"] is None: continue
    b = by.setdefault(r["day_mode"], dict(days=0, usd=0.0)); b["days"] += 1; b["usd"] += r["claude_bot_usd"]
n = len(rows); called = sum(1 for r in rows if "no call" not in r["mode"]); changed = sum(1 for r in rows if r["effect_usd"] != 0)
out = dict(updated_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"), first=str(FIRST), days=n, days_with_call=called,
           days_agent_changed_result=changed, baseline_usd=round(cum_b), agent_usd=round(cum_a), agent_effect_usd=round(cum_a - cum_b),
           verdict=("too early (<20 days)" if n < 20 else "agent helps" if cum_a - cum_b > 0 else "agent does not help"),
           claude_bot_by_mode={k: dict(days=v["days"], usd=round(v["usd"]), avg=round(v["usd"] / v["days"])) for k, v in by.items()},
           trend_a_last_60d=dict(trades=hist_n, total_R=round(hist_R, 2)), rows=rows)
os.makedirs(os.path.join(ROOT, "state"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "state", "regime_score.json"), "w"), indent=1)
m = lambda v: f"{'+' if v >= 0 else '-'}${abs(v):,.0f}"
md = [f"# Agent regime scorecard (paper)", "", f"_Updated {out['updated_utc']} UTC. Counting from {FIRST}._", "",
      "Does the agent's event check beat the fixed rule alone?", "",
      "| | Result |", "|---|---|",
      f"| Days scored | {n} ({called} with an agent call) |",
      f"| Fixed TREND-A rule alone | {m(cum_b)} |",
      f"| Same rule with the agent's size / veto | {m(cum_a)} |",
      f"| **Agent effect** | **{m(cum_a - cum_b)}** |",
      f"| Verdict | {out['verdict']} |", "",
      f"Context: TREND-A on QQQ, last 60 days: {hist_n} trades, {hist_R:+.2f}R in total.", "",
      "## Claude bot real paper P&L by regime mode", "| Mode | Days | Total | Per day |", "|---|---|---|---|"]
md += [f"| {k} | {v['days']} | {m(v['usd'])} | {m(v['avg'])} |" for k, v in out["claude_bot_by_mode"].items()] or ["| - | | | |"]
md += ["", "## Day by day", "| Day | Regime | Size | TREND-A | Signal | Rule alone | With agent | Effect | Why |", "|---|---|---|---|---|---|---|---|---|"]
md += [f"| {r['day']} | {r['mode']} | x{r['size']:.2f} | {'on' if r['plan_on'] else 'OFF'} | {r['signal']} ({r['note']}) | {m(r['base_usd'])} | {m(r['agent_usd'])} | {m(r['effect_usd'])} | {r['reason'][:80]} |"
       for r in reversed(rows)] or ["| - | | | | | | | | |"]
open(os.path.join(ROOT, "logs", "regime_score.md"), "w").write("\n".join(md) + "\n")
print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1)); print(f"{len(rows)} rows")
