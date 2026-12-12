"""12 Dec 2026: monthly TLT/IAU rotation ('rot') in bf_live - decides on first run, month-end and after a missed month-end;
switches by closing the old ETF, holds otherwise, is never closed by time exits / flatten."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
os.environ.setdefault("ALPACA_KEY", "x"); os.environ.setdefault("ALPACA_SECRET", "y")
os.environ["BF_DRY"] = "true"
import numpy as np, bf_live
from datetime import date
ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)
td = [date(2026, 12, d) for d in (14, 15, 16, 17, 18, 21, 22, 23, 24, 28, 29, 30, 31)] + [date(2027, 1, d) for d in (4, 5, 6, 7)] + \
     [date(2027, 1, d) for d in (25, 26, 27, 28, 29)] + [date(2027, 2, d) for d in (1, 2)]
ST = {"id": "rot", "kind": "rot", "p": {"w": 0.5, "lb": 126, "at": "15:50"}, "symbols": ["TLT", "IAU"]}
e = bf_live.Engine.__new__(bf_live.Engine)
e.cfg = {"name": "t", "virtual_equity": 50000, "max_open": 10, "strategies": [ST]}
e.ledger = {"start_equity": 50000.0, "baseline_equity": 50000.0, "days": {}, "open_daily": {}}
e.open = {}; e.n_orders = 0; e.tag = "bf1214"; e.shift = 0; e._tdays = td
e.equity = lambda: 50000.0
PX = {"TLT": 90.0, "IAU": 60.0}
e.price = lambda s: PX[s]
def hist(tlt0, iau0):   # 300 daily closes; the one 126 days back is what matters
    a = np.full(300, tlt0); b = np.full(300, iau0); return {"TLT": a, "IAU": b}
def day(d):
    e.today = d; e.done = set(); e.tag = f"bf{d:%m%d}"
    e.run_strategy(ST, 15 * 60 + 51)
# 1) first run ever, mid-month: IAU +20%, TLT -10% -> buy IAU 50% = 416 shares
e.daily_close = hist(100.0, 50.0); day(date(2026, 12, 14))
check("first run decides: IAU held", "IAU" in e.ledger["open_daily"] and e.open["IAU"]["qty"] == 416)
check("rot_last = previous month", e.ledger.get("rot_last") == "2026-11")
# 2) next day mid-month: no change even if momentum flips
e.daily_close = hist(50.0, 100.0); day(date(2026, 12, 15))
check("mid-month: still IAU, no TLT", "IAU" in e.ledger["open_daily"] and "TLT" not in e.ledger["open_daily"])
# 3) time exits and flatten do not touch it
e.flattened = False
class TC:
    def get_all_positions(self): return []
e.tc = TC(); e.time_exits(15 * 60 + 59)
check("time_exits / flatten keep IAU", "IAU" in e.open and "IAU" in e.ledger["open_daily"])
# 4) month-end 31 Dec: TLT +80%, IAU -40% -> switch to TLT
day(date(2026, 12, 31))
check("month-end switch: IAU closed, TLT bought", "IAU" not in e.ledger["open_daily"] and "TLT" in e.ledger["open_daily"] and "IAU" not in e.open)
check("TLT qty 277 (25k/90)", e.open["TLT"]["qty"] == 277)
check("rot_last = 2026-12", e.ledger["rot_last"] == "2026-12")
# 5) January days: hold
day(date(2027, 1, 4)); check("4 Jan hold TLT", "TLT" in e.ledger["open_daily"])
# 6) Jan month-end missed (no run 29 Jan); 1 Feb: both negative -> catch-up decision -> cash
e.daily_close = hist(200.0, 200.0); day(date(2027, 2, 1))
check("missed month-end -> catch-up on 1 Feb -> cash", not [s for s, r in e.ledger["open_daily"].items() if r["sid"] == "rot"])
check("rot_last = 2027-01 after catch-up", e.ledger["rot_last"] == "2027-01")
# 7) missing data -> no decision, no crash
e.ledger["rot_last"] = None; e.daily_close = {"TLT": np.full(50, 1.0), "IAU": np.full(300, 1.0)}; day(date(2027, 2, 2))
check("short history -> no trade, rot_last unset", e.ledger["rot_last"] is None and not e.open)
# 8) other sleeves' exits ignore rot holdings
e.daily_close = hist(100.0, 50.0); day(date(2027, 2, 2))
e.done = set(); e.bars = {}; e.mrd_exits(15 * 60 + 51); e.tom_exits(15 * 60 + 51); e.pead_exits(15 * 60 + 51)
check("mrd/tom/pead exits leave IAU alone", "IAU" in e.ledger["open_daily"])
# 9) adjusted closes (dividends) are used when the data client returns them
import pandas as pd, types
from zoneinfo import ZoneInfo
days = pd.date_range("2026-01-02", periods=300, freq="B", tz=ZoneInfo("America/New_York"))
def mk(sym, v): return pd.DataFrame({"close": np.full(300, v)}, index=pd.MultiIndex.from_product([[sym], days], names=["symbol", "timestamp"]))
class DC:
    def get_stock_bars(self, req): return types.SimpleNamespace(df=pd.concat([mk("TLT", 85.0), mk("IAU", 70.0)]))
e.dc = DC(); e.ledger = {"start_equity": 50000.0, "baseline_equity": 50000.0, "days": {}, "open_daily": {}}; e.open = {}
e.daily_close = hist(95.0, 70.0)          # raw: TLT 90/95-1 = -5% ; adjusted: 90/85-1 = +5.9% -> TLT
day(date(2027, 2, 2))
check("adjusted closes used: TLT +5.9% (raw would be -5.3%) -> TLT bought", "TLT" in e.ledger["open_daily"])
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
