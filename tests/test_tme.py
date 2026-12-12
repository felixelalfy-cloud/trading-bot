"""13 Dec 2026: Treasury month-end sleeve 'tme' (kind tom, pre=4, post=0): buy VGLT on the 4th-last trading day of the month,
sell on the last trading day of the same month. Also checks the live config and that the old GLD TOM (post=3) still works."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y")
os.environ["BF_DRY"] = "true"
import bf_live
from datetime import date

ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
# Dec 2026: 24 Dec open, 25 Dec closed; Jan 2027
td = [date(2026, 12, d) for d in (21, 22, 23, 24, 28, 29, 30, 31)] + [date(2027, 1, d) for d in (4, 5, 6, 7)]
e = bf_live.Engine.__new__(bf_live.Engine)
go, ex = e.tom_dates(date(2026, 12, 28), td, pre=4, post=0)
check("28 Dec = 4th-last trading day -> enter", go)
check("exit = last trading day of Dec (31 Dec)", ex == date(2026, 12, 31))
for d in (24, 29, 30, 31):
    check(f"{d} Dec -> no entry", not e.tom_dates(date(2026, 12, d), td, pre=4, post=0)[0])
go, ex = e.tom_dates(date(2026, 12, 31), td)            # old GLD TOM defaults unchanged
check("old TOM default: 31 Dec enter, exit 6 Jan", go and ex == date(2027, 1, 6))

cfg = json.load(open(os.path.join(ROOT, "research/brute/live_tomorrow.json")))
tme = [s for s in cfg["strategies"] if s["id"] == "tme"]
check("live config has tme", len(tme) == 1)
st = tme[0]
check("tme = kind tom, VGLT, pre 4, post 0, w 0.5, catchup", st["kind"] == "tom" and st["symbols"] == ["VGLT"] and st["p"]["pre"] == 4 and st["p"]["post"] == 0 and st["p"]["w"] == 0.5 and st["p"].get("catchup") is True)
rot_syms = {s for x in cfg["strategies"] if x["kind"] != "tom" for s in x["symbols"]}
check("VGLT used by no other sleeve", "VGLT" not in rot_syms)
n_slots = sum(len(x["symbols"]) for x in cfg["strategies"] if x["kind"] in ("mrd",)) + 5 + 1 + 1
check(f"max_open {cfg.get('max_open')} >= MRD 3 + PEAD 5 + ROT 1 + TME 1", cfg.get("max_open", 40) >= n_slots)

# full flow in DRY mode
e.cfg = {"name": "t", "virtual_equity": 50000, "max_open": 10, "strategies": [st]}
e.today = date(2026, 12, 28); e.ledger = {"start_equity": 50000.0, "baseline_equity": 50000.0, "days": {}, "open_daily": {}}
e.done = set(); e.open = {}; e.n_orders = 0; e.tag = "bf1228"; e.shift = 0; e._tdays = td
e.equity = lambda: 50000.0; e.price = lambda s: 60.0; e.fit_gross = lambda n, sid, sym: n
e.s_tom(st, "VGLT", None, 15 * 60 + 50, st["p"])
check("entered VGLT 416 shares (50% of 50k / 60)", e.open.get("VGLT", {}).get("qty") == 416)
check("ledger exit 2026-12-31", e.ledger["open_daily"]["VGLT"]["exit"] == "2026-12-31")
e.today = date(2026, 12, 28); e.done = set(); e.tom_exits(15 * 60 + 50)
check("not closed on entry day", "VGLT" in e.ledger["open_daily"])
e.today = date(2026, 12, 29); e.done = set(); e.time_exits(15 * 60 + 58); e.tom_exits(15 * 60 + 50)
check("held on 29 Dec (time_exits + tom_exits)", "VGLT" in e.open and "VGLT" in e.ledger["open_daily"])
e.today = date(2026, 12, 31); e.done = set(); e.tom_exits(15 * 60 + 50)
check("closed on 31 Dec", "VGLT" not in e.ledger["open_daily"] and "VGLT" not in e.open)
e.today = date(2026, 12, 21); e.done = set(); e.open = {}
e.s_tom(st, "VGLT", None, 15 * 60 + 50, st["p"])
check("no entry on 21 Dec", "VGLT" not in e.open)
# catch-up: entry day 28 Dec missed
def fresh(day, ledger=None):
    e.today = day; e.done = set(); e.open = {}
    e.ledger = ledger or {"start_equity": 50000.0, "baseline_equity": 50000.0, "days": {}, "open_daily": {}}
    e.s_tom(st, "VGLT", None, 15 * 60 + 50, st["p"])
fresh(date(2026, 12, 29))
check("catch-up on 29 Dec (day -3) when 28 Dec was missed", "VGLT" in e.open and e.ledger["open_daily"]["VGLT"]["exit"] == "2026-12-31")
check("tom_month marks Dec", e.ledger.get("tom_month", {}).get("tme") == "2026-12")
L = e.ledger; e.today = date(2026, 12, 30); e.done = set()
e.s_tom(st, "VGLT", None, 15 * 60 + 50, st["p"])
check("no second buy on 30 Dec (already held)", e.ledger["open_daily"]["VGLT"]["since"] == "2026-12-29")
fresh(date(2026, 12, 30))
check("catch-up on 30 Dec (day -2)", "VGLT" in e.open)
fresh(date(2026, 12, 31))
check("never buy on the last day", "VGLT" not in e.open)
fresh(date(2026, 12, 30), {"start_equity": 50000.0, "baseline_equity": 50000.0, "days": {}, "open_daily": {}, "tom_month": {"tme": "2026-12"}})
check("no catch-up if this month's trade already happened (bought+sold or held)", "VGLT" not in e.open)
fresh(date(2026, 12, 24))
check("no catch-up before the window (24 Dec)", "VGLT" not in e.open)
st_nc = dict(st); st_nc["p"] = dict(st["p"], catchup=False)
e.today = date(2026, 12, 29); e.done = set(); e.open = {}; e.ledger = {"open_daily": {}, "days": {}}
e.s_tom(st_nc, "VGLT", None, 15 * 60 + 50, st_nc["p"])
check("catchup off -> no late buy", "VGLT" not in e.open)
# GLD-style TOM (post 3) never catches up
gst = {"id": "tom", "kind": "tom", "p": {"w": 0.33, "at": "15:50", "catchup": True}, "symbols": ["GLD"]}
e.today = date(2027, 1, 4); e.done = set(); e.open = {}; e.ledger = {"open_daily": {}, "days": {}}
e.s_tom(gst, "GLD", None, 15 * 60 + 50, gst["p"])
check("post-3 TOM has no catch-up", "GLD" not in e.open)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
