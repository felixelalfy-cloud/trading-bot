"""8 Dec 2026: bf_live virtual ledger - day P&L from close equity (MRD holds overnight, so round trips miss it)."""
import os, sys, types
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y")
import bf_live
from datetime import date

def eng(ledger, today):
    e = bf_live.Engine.__new__(bf_live.Engine)
    e.cfg = {"virtual_equity": 50000}; e.ledger = ledger; e.today = today
    return e

ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)

L = {"start_equity": 50000.0, "baseline_equity": 94789.69, "days": {}, "open_daily": {}}
e = eng(L, date(2026, 12, 8)); e.record_equity_day(50000.0)            # day 1: bought at 15:50, flat P&L
check("day 1 P&L 0", L["days"]["2026-12-08"] == 0.0)
e = eng(L, date(2026, 12, 9)); e.record_equity_day(50420.5)            # day 2: sold, +420.50
check("day 2 P&L = equity change (+420.50)", L["days"]["2026-12-09"] == 420.5)
check("realized = equity - start", L["realized"] == 420.5)
e.record_equity_day(50400.0)                                           # same day re-run must not double count
check("re-run same day overwrites, no double count", L["days"]["2026-12-09"] == 400.0 and L["realized"] == 400.0)
e = eng(L, date(2026, 12, 10)); e.record_equity_day(49900.0)
check("day 3 loss -500 vs prev close", L["days"]["2026-12-10"] == -500.0)
L2 = {"start_equity": 50000.0, "days": {}}
e = eng(L2, date(2026, 12, 8)); e.record_equity_day(49750.0)
check("first day vs start 50,000", L2["days"]["2026-12-08"] == -250.0)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
