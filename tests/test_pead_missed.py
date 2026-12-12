"""12 Dec 2026: PEAD hold counts trading days from the Alpaca calendar, so missed engine days (workflow off, late cron)
do not stretch the 40-day hold. Falls back to the run counter when the calendar fails."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y")
os.environ["BF_DRY"] = "true"
import bf_live
from datetime import date

ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)

TD = [date(2027, 1, d) for d in (4, 5, 6, 7, 8, 11, 12, 13, 14, 15, 19, 20)]   # 18 Jan = holiday
class Day:
    def __init__(s, d): s.date = d
class TC:
    def get_calendar(self, req): return [Day(d) for d in TD if req.start <= d <= req.end]
class BadTC:
    def get_calendar(self, req): raise RuntimeError("api down")

def engine(tc, hold=5):
    e = bf_live.Engine.__new__(bf_live.Engine)
    e.cfg = {"strategies": [{"id": "pead", "kind": "pead", "p": {"hold": hold, "at": "15:50"}, "symbols": ["AAA"]}]}
    e.ledger = {"open_daily": {"AAA": {"sid": "pead", "since": "2027-01-05", "days": 0}}}
    e.open = {"AAA": dict(sid="pead", side=1, qty=10, exit_tm=None, daily=True)}
    e.done = set(); e.tc = tc
    e.closed = []; e.close = lambda sym, why: (e.closed.append(sym), e.open.pop(sym, None))
    return e

e = engine(TC())
check("held_tdays 5 Jan -> 6 Jan = 1", (setattr(e, "today", date(2027, 1, 6)) or e.held_tdays("2027-01-05")) == 1)
e.today = date(2027, 1, 19)
check("held_tdays skips weekend + holiday (5 Jan -> 19 Jan = 9)", e.held_tdays("2027-01-05") == 9)
# normal daily runs: 6,7,8 -> days 1..3, then engine off until 12 Jan (missed 11 Jan) -> day 5 -> exit at hold 5
for d in (6, 7, 8):
    e.today = date(2027, 1, d); e.done = set(); e.pead_exits(15 * 60 + 50)
check("3 normal runs -> days 3, still held", e.ledger["open_daily"]["AAA"]["days"] == 3 and "AAA" in e.open)
e.today = date(2027, 1, 12); e.done = set(); e.pead_exits(15 * 60 + 50)
check("missed 11 Jan counted -> day 5 = hold -> closed", "AAA" in e.closed and "AAA" not in e.ledger["open_daily"])
# calendar failure -> old counter behaviour
e2 = engine(BadTC())
for d in (6, 7, 8, 12):
    e2.today = date(2027, 1, d); e2.done = set(); e2.pead_exits(15 * 60 + 50)
check("calendar down -> counter only (4 runs = day 4, held)", e2.ledger["open_daily"]["AAA"]["days"] == 4 and not e2.closed)
# calendar never lowers the counter
e3 = engine(TC()); e3.ledger["open_daily"]["AAA"]["days"] = 3
e3.today = date(2027, 1, 7); e3.done = set(); e3.pead_exits(15 * 60 + 50)
check("calendar never lowers the counter (3+1 = 4 > cal 2)", e3.ledger["open_daily"]["AAA"]["days"] == 4)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
