"""12 Dec 2026: optional late pass (cfg late_pass "15:58"): MRD with p.at == late_pass trades once near the bell, not at 15:50/15:55;
nothing changes when late_pass is unset."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y")
os.environ["BF_DRY"] = "true"
import pandas as pd, bf_live
from datetime import date
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
def eng(at, late):
    e = bf_live.Engine.__new__(bf_live.Engine)
    st = {"id": "mrd", "kind": "mrd", "p": {"ibs": 0.3, "rsi": 20, "exit_ibs": 0.7, "max_hold": 1, "at": at}, "symbols": ["QQQ"]}
    e.cfg = {"name": "t", "virtual_equity": 50000, "max_open": 10, "strategies": [st]}
    if late: e.cfg["late_pass"] = late
    e.ledger = {"start_equity": 50000.0, "baseline_equity": 50000.0, "days": {}, "open_daily": {}}
    e.open = {}; e.done = set(); e.n_orders = 0; e.tag = "bf1214"; e.shift = 0; e.today = date(2026, 12, 14)
    e.equity = lambda: 50000.0; e.price = lambda s: 500.0
    e.bars = {"QQQ": pd.DataFrame({"open": [510.0], "high": [512.0], "low": [499.0], "close": [500.0], "volume": [1]})}
    e.fetch_bars = lambda: True
    e.mr_state = lambda sym, g: dict(ibs=0.08, rsi=9.0, sma200=450.0, c=500.0)
    return e, st
e, st = eng("15:58", "15:58")
e.run_strategy(st, 15 * 60 + 50); e.run_strategy(st, 15 * 60 + 55)
check("late MRD does not trade at 15:50 / 15:55", not e.open)
e.late_pass(15 * 60 + 57); check("not before 15:58", not e.open)
e.late_pass(15 * 60 + 58); check("late pass buys QQQ 100 shares (1 symbol = full slot, 50k / 500)", e.open.get("QQQ", {}).get("qty") == 100 and "QQQ" in e.ledger["open_daily"])
n = e.n_orders; e.late_pass(15 * 60 + 59); check("late pass runs once", e.n_orders == n)
e, st = eng("15:50", None)
e.late_pass(15 * 60 + 58); check("no late_pass in cfg -> nothing", not e.open)
e.run_strategy(st, 15 * 60 + 50); check("normal 15:50 MRD unchanged", "QQQ" in e.open)
e, st = eng("15:50", "15:58")
e.late_pass(15 * 60 + 58); check("late_pass set but sleeve at 15:50 -> late pass skips it", not e.open)
# next day: late exit at 15:58
e, st = eng("15:58", "15:58"); e.ledger["open_daily"]["QQQ"] = {"sid": "mrd", "since": "2026-12-11", "days": 0}
e.mr_state = lambda sym, g: dict(ibs=0.9, rsi=80.0, sma200=450.0, c=520.0)
e.late_pass(15 * 60 + 58); check("late pass exits the held MRD position", "QQQ" not in e.ledger["open_daily"])
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
