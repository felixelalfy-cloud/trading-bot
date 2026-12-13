"""13 Dec 2026: optional market-on-close orders (strategy p.moc). Off by default -> DAY market orders as before;
on -> 'cls' entry and exit before 15:49 NY, DAY order after the Alpaca MOC cutoff; pending MOC entries are not dropped
by sync_closed and queued MOC exits are not replaced by the safety flatten."""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y")
os.environ["BF_DRY"] = "true"
import pandas as pd, bf_live
from datetime import date
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
def eng(at, moc, now):
    e = bf_live.Engine.__new__(bf_live.Engine)
    p = {"ibs": 0.3, "rsi": 20, "exit_ibs": 0.7, "max_hold": 1, "at": at}
    if moc is not None: p["moc"] = moc
    st = {"id": "mrd", "kind": "mrd", "p": p, "symbols": ["QQQ"]}
    e.cfg = {"name": "t", "virtual_equity": 50000, "max_open": 10, "strategies": [st]}
    e.ledger = {"start_equity": 50000.0, "baseline_equity": 50000.0, "days": {}, "open_daily": {}}
    e.open = {}; e.done = set(); e.n_orders = 0; e.tag = "bf1214"; e.shift = 0; e.today = date(2026, 12, 14)
    e.equity = lambda: 50000.0; e.price = lambda s: 500.0; e.now_min = lambda: now
    e.bars = {"QQQ": pd.DataFrame({"open": [510.0], "high": [512.0], "low": [499.0], "close": [500.0], "volume": [1]})}
    e.mr_state = lambda sym, g: dict(ibs=0.08, rsi=9.0, sma200=450.0, c=500.0)
    return e, st
e, st = eng("15:50", None, 15 * 60 + 50); e.run_strategy(st, 15 * 60 + 50)
check("default (no moc) -> DAY order, unchanged", e.open.get("QQQ", {}).get("tif") == "day")
e, st = eng("15:45", True, 15 * 60 + 45); e.run_strategy(st, 15 * 60 + 45)
check("moc on, 15:45 -> cls entry", e.open.get("QQQ", {}).get("tif") == "cls" and "QQQ" in e.ledger["open_daily"])
e, st = eng("15:50", True, 15 * 60 + 50); e.run_strategy(st, 15 * 60 + 50)
check("moc on but 15:50 (after cutoff) -> DAY order", e.open.get("QQQ", {}).get("tif") == "day")
e, st = eng("15:45", False, 15 * 60 + 45); e.run_strategy(st, 15 * 60 + 45)
check("moc false -> DAY", e.open.get("QQQ", {}).get("tif") == "day")
# exit next day
e, st = eng("15:45", True, 15 * 60 + 45); e.ledger["open_daily"]["QQQ"] = {"sid": "mrd", "since": "2026-12-11", "days": 0}
e.mr_state = lambda sym, g: dict(ibs=0.9, rsi=80.0, sma200=450.0, c=520.0)
e.mrd_exits(15 * 60 + 45); check("moc exit -> cls close", getattr(e, "last_close_tif", None) == "cls" and "QQQ" not in e.ledger["open_daily"])
e, st = eng("15:50", None, 15 * 60 + 50); e.ledger["open_daily"]["QQQ"] = {"sid": "mrd", "since": "2026-12-11", "days": 0}
e.mr_state = lambda sym, g: dict(ibs=0.9, rsi=80.0, sma200=450.0, c=520.0)
e.mrd_exits(15 * 60 + 50); check("default exit -> DAY close", getattr(e, "last_close_tif", None) == "day")
# sync_closed must keep a pending cls entry (non-dry path)
class TC:
    def get_all_positions(self): return []
e, st = eng("15:45", True, 15 * 60 + 45); e.tc = TC()
e.open = {"QQQ": dict(sid="mrd", side=1, qty=100, daily=True, t=time.time() - 120, tif="cls"),
          "SPY": dict(sid="x", side=1, qty=1, daily=False, t=time.time() - 120)}
dry = bf_live.DRY; bf_live.DRY = False
try: e.sync_closed()
finally: bf_live.DRY = dry
check("sync_closed keeps pending MOC entry, drops vanished normal one", "QQQ" in e.open and "SPY" not in e.open)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
