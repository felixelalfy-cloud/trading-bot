"""11 Dec 2026: GLD turn-of-month in bf_live - entry on last trading day, exit on 3rd trading day of next month."""
import os, sys, types
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y")
os.environ["BF_DRY"] = "true"
import bf_live
from datetime import date

ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)

# Dec 2026 / Jan 2027 trading days (Christmas 25 Dec and 1 Jan closed)
td = [date(2026, 12, d) for d in (28, 29, 30, 31)] + [date(2027, 1, d) for d in (4, 5, 6, 7)]
e = bf_live.Engine.__new__(bf_live.Engine)
go, ex = e.tom_dates(date(2026, 12, 31), td)
check("31 Dec = last trading day -> enter", go)
check("exit = 3rd trading day of Jan (6 Jan)", ex == date(2027, 1, 6))
go, _ = e.tom_dates(date(2026, 12, 30), td)
check("30 Dec -> no entry", not go)

# full flow in DRY mode
cfg = {"name": "t", "virtual_equity": 50000, "strategies": [{"id": "tom", "kind": "tom", "p": {"w": 0.33, "at": "15:50"}, "symbols": ["GLD"]}]}
e.cfg = cfg; e.today = date(2026, 12, 31); e.ledger = {"start_equity": 50000.0, "baseline_equity": 50000.0, "days": {}, "open_daily": {}}
e.done = set(); e.open = {}; e.n_orders = 0; e.tag = "bf1231"; e.shift = 0; e._tdays = td
e.cfg["max_open"] = 10
e.equity = lambda: 50000.0; e.price = lambda s: 250.0
e.s_tom(cfg["strategies"][0], "GLD", None, 15 * 60 + 50, cfg["strategies"][0]["p"])
check("entered GLD 66 shares (33% of 50k / 250)", e.open.get("GLD", {}).get("qty") == 66)
check("ledger holds exit date 2027-01-06", e.ledger["open_daily"]["GLD"]["exit"] == "2027-01-06")
# next days: time_exits must NOT close it
e.today = date(2027, 1, 4); e.done = set()
e.time_exits(15 * 60 + 55)
check("not closed on 4 Jan by time_exits", "GLD" in e.open)
e.tom_exits(15 * 60 + 50)
check("not closed on 4 Jan by tom_exits", "GLD" in e.ledger["open_daily"])
e.today = date(2027, 1, 6); e.done = set()
e.tom_exits(15 * 60 + 50)
check("closed on 6 Jan", "GLD" not in e.ledger["open_daily"] and "GLD" not in e.open)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
