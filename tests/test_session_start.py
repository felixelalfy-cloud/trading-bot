"""13 Dec 2026: jobs may start long before the open (late crons + hand-over chain). The engine must (a) stop at once on a
market holiday / weekend (calendar has no session today), (b) take the half-day early close from the calendar when the
market is not open yet, (c) keep the old behaviour when the calendar call fails."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y"); os.environ["BF_DRY"] = "true"
import bf_live
from datetime import date, datetime
from types import SimpleNamespace as NS
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
class Stop(Exception): pass
class TC:
    def __init__(self, cal, open_=False, fail=False): self.cal, self.open_, self.fail = cal, open_, fail
    def get_clock(self): return NS(is_open=self.open_, next_close=None)
    def get_calendar(self, req):
        if self.fail: raise RuntimeError("api down")
        return self.cal
def eng(tc, today):
    e = bf_live.Engine.__new__(bf_live.Engine)
    e.cfg = {"name": "t", "strategies": [], "virtual_equity": 50000}; e.syms = []; e.tc = tc; e.today = today; e.shift = 0
    e.equity = lambda: 50000.0
    def stop(): raise Stop()
    e.fetch_daily = stop
    return e
e = eng(TC([]), date(2026, 12, 25))
check("holiday: run() returns 'closed' before any work", e.run() == "closed")
e = eng(TC([NS(date=date(2026, 12, 24), open=datetime(2026, 12, 24, 9, 30), close=datetime(2026, 12, 24, 13, 0))]), date(2026, 12, 24))
try: e.run()
except Stop: pass
check("half day before the open: shift 180 from the calendar", e.shift == 180 and e.hm("15:50") == 12 * 60 + 50)
e = eng(TC([NS(date=date(2026, 12, 14), open=datetime(2026, 12, 14, 9, 30), close=datetime(2026, 12, 14, 16, 0))]), date(2026, 12, 14))
try: e.run()
except Stop: pass
check("normal day: shift 0, engine continues to work", e.shift == 0)
e = eng(TC([], fail=True), date(2026, 12, 14))
try: r = e.run()
except Stop: r = "continued"
check("calendar failure: old behaviour (continues)", r == "continued" and e.shift == 0)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
