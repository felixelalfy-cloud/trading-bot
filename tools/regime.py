"""REGIME of the day  (added 16 Nov 2026)  -  the agent's event check, as a file the bot obeys.

Claude (scheduled task, before the US open and again in the afternoon) reads news + the event calendar
(Fed, CPI/jobs, big earnings, huge IPOs, political shocks) and classifies TODAY:
  normal : nothing special                           -> size 1.0,  TREND-A on
  event  : a big event is still OPEN during US hours -> size 0.75, TREND-A on   (defaults, can be overridden)
  stress : a shock with no precedent, still unfolding -> size 0.25, TREND-A off
STRICTNESS, tested 16 Nov 2026 on 10.5 years of NQ (research/regime/strictness.py, 796 TREND-A trades, +125R):
  cutting size on mechanically "scary" days LOST money: 8:30 data days are the rule's BEST days (+0.27R, cut = -30..-60R),
  gap >= 1% / 1.5% / 2% days (cut = -4..-18R), wide first 35 min (-9..-32R). Only FOMC DECISION days were bad
  (-0.31R, n=16, negative in both halves) -> TREND-A off there. So: lenient by default, veto rarely.
The bot (claude_bot.py) then: multiplies every trade's risk by size (0..1, never above 1),
skips the fixed TREND-A rule when plan is off, and closes everything when --flatten is set.
The agent can only make the bot SAFER. Hard limits in claude_bot.py are untouched.

Usage:
  python tools/regime.py --mode event --reason "Nvidia earnings after the close" --events "NVDA earnings 16:20 NY"
  python tools/regime.py --mode stress --size 0 --plan off --flatten --reason "..."
  python tools/regime.py --mode normal --reason "no scheduled events, quiet overnight"
Writes ideas/regime.json and appends every call to logs/regime_log.csv (so calls can be scored later:
tools/regime_score.py). No packages needed.
"""
import argparse, csv, json, os, datetime as dt
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "ideas", "regime.json"); LOG = os.path.join(ROOT, "logs", "regime_log.csv")
DEFAULTS = {"normal": (1.0, True), "event": (0.75, True), "stress": (0.25, False)}

ap = argparse.ArgumentParser()
ap.add_argument("--mode", required=True, choices=list(DEFAULTS))
ap.add_argument("--size", type=float, help="0..1 size multiplier (default by mode)")
ap.add_argument("--plan", choices=["on", "off"], help="TREND-A rule allowed today (default by mode)")
ap.add_argument("--flatten", action="store_true", help="close all Claude-bot trades now, no new entries while set")
ap.add_argument("--reason", required=True, help="one line: the main driver")
ap.add_argument("--events", default="", help="known events today/tomorrow with NY times, separated by ;")
a = ap.parse_args()

now = dt.datetime.now(ZoneInfo("America/New_York"))
size_d, plan_d = DEFAULTS[a.mode]
size = min(1.0, max(0.0, a.size if a.size is not None else size_d))
plan_ok = (a.plan == "on") if a.plan else plan_d
out = dict(date=str(now.date()), written_ny=now.strftime("%Y-%m-%d %H:%M"), mode=a.mode, size_mult=round(size, 2),
           plan_ok=plan_ok, flatten=bool(a.flatten), reason=a.reason.strip()[:200],
           events=[e.strip() for e in a.events.split(";") if e.strip()],
           meaning="agent's event check: can only shrink size / switch TREND-A off / flatten; hard limits stay in claude_bot.py")
os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(out, open(OUT, "w"), indent=1)
os.makedirs(os.path.dirname(LOG), exist_ok=True); new = not os.path.exists(LOG)
with open(LOG, "a", newline="") as fh:
    w = csv.writer(fh)
    if new: w.writerow(["date", "time_ny", "mode", "size_mult", "plan_ok", "flatten", "reason", "events"])
    w.writerow([out["date"], now.strftime("%H:%M"), a.mode, out["size_mult"], int(plan_ok), int(out["flatten"]),
                out["reason"], " ; ".join(out["events"])])
print(json.dumps(out, indent=1))
